"""
Reflex + Word-Guessing Game using Pygame

How to play:
"""

import pygame
import random
import sys
import json
import os
from datetime import datetime

# Window settings
WIDTH, HEIGHT = 800, 600
FPS = 60

# Game states
LETTER_PHASE = "LETTER_PHASE"
GUESS_PHASE = "GUESS_PHASE"
WIN = "WIN"
LOSE = "LOSE"
START_MENU = "START_MENU"
COUNTDOWN = "COUNTDOWN"
NAME_INPUT = "NAME_INPUT"
LEADERBOARD = "LEADERBOARD"

# Timing (milliseconds)
LETTER_DISPLAY_MS = 900 
GUESS_PHASE_MS = 10000

# Leaderboard
LEADERBOARD_FILE = os.path.join(os.path.dirname(__file__), "leaderboard.json")


def load_word_list():
    return [
        "abduct", "blight", "campus", "fluent", "monitor",
        "plague", "autumn", "dancer", "castle", "thrive",
        "backfire", "platinum", "claviers", "mountier", "sculptor",
        "handiwork", "flowchart", "campaign", "strongly", "windstorm",
        "blackout", "framework", "playhouse", "flintrock", "subfactor",
        "campfire", "downright", "planet", "blueprint", "graciously",
		"fabric", "jungle", "cradle", "staple",
		"camera", "grateful", "mountain", "windlace",
		"craftsmen", "guitar"
    ]



def jumble_word(word):
	"""Return a shuffled list of characters for the given word."""
	letters = list(word)

	if len(letters) > 1:
		while True:
			random.shuffle(letters)
			if ''.join(letters).lower() != word.lower():
				break
	return letters


class Game:
	def __init__(self):
		pygame.init()
		self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
		pygame.display.set_caption("WordRush")
		self.clock = pygame.time.Clock()

		# Fonts
		self.font_large = pygame.font.SysFont(None, 120)
		self.font_med = pygame.font.SysFont(None, 36)
		self.font_small = pygame.font.SysFont(None, 24)

		# Game data
		self.words = load_word_list()
		self.reset_game()

		# Start menu / countdown helpers
		self.start_button_rect = None
		self.countdown_start_ticks = None
		self.countdown_deadline = None
		self.countdown_seconds = 3

		# Player and leaderboard
		self.player_name = ""
		self.leaderboard = self.load_leaderboard()
		self.game_start_time = None

		# Show start menu on launch
		self.state = START_MENU

	def load_leaderboard(self):
		"""Load leaderboard from JSON file."""
		if os.path.exists(LEADERBOARD_FILE):
			try:
				with open(LEADERBOARD_FILE, 'r') as f:
					return json.load(f)
			except:
				return []
		return []

	def save_leaderboard(self):
		"""Save leaderboard to JSON file."""
		try:
			with open(LEADERBOARD_FILE, 'w') as f:
				json.dump(self.leaderboard, f, indent=2)
		except:
			pass

	def add_to_leaderboard(self, player_name, time_taken):
		"""Add player and time to leaderboard and save."""
		self.leaderboard.append({
			"name": player_name,
			"time": round(time_taken, 2)
		})
		# Sort by time (ascending) and keep top 10
		self.leaderboard.sort(key=lambda x: x["time"])
		self.leaderboard = self.leaderboard[:10]
		self.save_leaderboard()

	def reset_game(self):
		"""Initialize game state for a new round."""
		self.state = LETTER_PHASE
		self.original_word = random.choice(self.words)
		self.jumbled_letters = jumble_word(self.original_word)
		self.current_index = 0
		self.game_start_time = pygame.time.get_ticks()

		# Timing for letter display
		self.letter_start_ticks = pygame.time.get_ticks()
		self.letter_deadline = self.letter_start_ticks + LETTER_DISPLAY_MS

		# Feedback (correct/incorrect) visual
		self.feedback_color = None
		self.feedback_end = 0

		# Guess phase input
		self.guess_text = ""
		self.guess_start_ticks = None
		self.guess_deadline = None

		# Result message
		self.result_message = ""

	def run(self):
		"""Main game loop."""
		running = True
		while running:
			dt = self.clock.tick(FPS)
			current_ticks = pygame.time.get_ticks()

			for event in pygame.event.get():
				if event.type == pygame.QUIT:
					running = False
				elif event.type == pygame.KEYDOWN:
					# Global keys
					if event.key == pygame.K_ESCAPE:
						running = False

					# Retry or change player after win/lose
					if self.state in (WIN, LOSE):
						if event.key == pygame.K_r:
							# Retry with same player
							self.start_countdown()
						elif event.key == pygame.K_n:
							# New player - go back to name input
							self.state = NAME_INPUT
							self.player_name = ""
						continue

					# Name input handling
					if self.state == NAME_INPUT:
						if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
							if self.player_name.strip():
								self.state = LEADERBOARD
						elif event.key == pygame.K_BACKSPACE:
							self.player_name = self.player_name[:-1]
						else:
							char = event.unicode
							if char and char.isprintable() and len(self.player_name) < 20:
								self.player_name += char
						continue

					# Start menu key handling
					if self.state == START_MENU:
						if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
							self.state = NAME_INPUT
							self.player_name = ""
						continue

					# Leaderboard - press any key to continue
					if self.state == LEADERBOARD:
						self.start_countdown()
						continue

					# Route to state-specific handlers
					if self.state == LETTER_PHASE:
						self.handle_letter_key(event)
					elif self.state == GUESS_PHASE:
						self.handle_guess_key(event)

				elif event.type == pygame.MOUSEBUTTONDOWN:
					# Allow clicking the Start button on the menu
					if self.state == START_MENU and event.button == 1:
						if self.start_button_rect and self.start_button_rect.collidepoint(event.pos):
							self.state = NAME_INPUT
							self.player_name = ""

			# Update timers and state transitions
			if self.state == LETTER_PHASE:
				# Check timeout for current letter
				if current_ticks > self.letter_deadline:
					# Time expired for current letter -> lose
					self.state = LOSE
					self.result_message = "Time expired!"

			elif self.state == GUESS_PHASE:
				# Check guess phase timeout
				if current_ticks > self.guess_deadline:
					# Time expired; check if guess is correct (case-insensitive)
					if self.guess_text.strip().lower() == self.original_word.lower():
						self.state = WIN
						self.result_message = "Correct! You win."
						# Calculate and save time
						if self.player_name and self.game_start_time:
							time_taken = (current_ticks - self.game_start_time) / 1000.0
							self.add_to_leaderboard(self.player_name, time_taken)
					else:
						self.state = LOSE
						self.result_message = "Wrong guess or time ran out."

			elif self.state == COUNTDOWN:
				# When countdown finishes, start a new round
				if current_ticks > self.countdown_deadline:
					self.reset_game()

			# Draw everything
			self.draw()

		pygame.quit()
		sys.exit()

	def handle_letter_key(self, event):
		"""Handle key presses during the letter challenge phase."""
		# Only consider printable characters; use event.unicode for letters
		char = event.unicode
		if not char:
			return
		# Compare case-insensitive
		expected = self.jumbled_letters[self.current_index]
		if char.lower() == expected.lower():
			# Correct input
			self.feedback_color = (0, 200, 0)  # green
			self.feedback_end = pygame.time.get_ticks() + 300

			# Advance to next letter or to guess phase
			self.current_index += 1
			if self.current_index >= len(self.jumbled_letters):
				# All letters entered correctly; start guess phase
				self.state = GUESS_PHASE
				self.guess_text = ""
				self.guess_start_ticks = pygame.time.get_ticks()
				self.guess_deadline = self.guess_start_ticks + GUESS_PHASE_MS
			else:
				# Start timing for next letter
				self.letter_start_ticks = pygame.time.get_ticks()
				self.letter_deadline = self.letter_start_ticks + LETTER_DISPLAY_MS

		else:
			# Incorrect key -> lose immediately
			self.feedback_color = (200, 0, 0)  # red
			self.feedback_end = pygame.time.get_ticks() + 600
			self.state = LOSE
			self.result_message = f"Wrong key: expected '{expected.upper()}'"

	def handle_guess_key(self, event):
		"""Handle text input during the guess phase."""
		# Use event.unicode for character input and handle special keys
		current_ticks = pygame.time.get_ticks()
		if event.key == pygame.K_BACKSPACE:
			self.guess_text = self.guess_text[:-1]
		elif event.key == pygame.K_RETURN or event.key == pygame.K_KP_ENTER:
			# Submit guess immediately
			if self.guess_text.strip().lower() == self.original_word.lower():
				self.state = WIN
				self.result_message = "Correct! You win."
				# Calculate and save time
				if self.player_name and self.game_start_time:
					time_taken = (current_ticks - self.game_start_time) / 1000.0
					self.add_to_leaderboard(self.player_name, time_taken)
			else:
				self.state = LOSE
				self.result_message = "Incorrect guess."
		else:
			# Append printable character (ignore non-character keys)
			char = event.unicode
			if char and char.isprintable():
				self.guess_text += char


	def start_countdown(self):
		"""Begin the 3-second countdown before starting a round."""
		self.countdown_start_ticks = pygame.time.get_ticks()
		self.countdown_deadline = self.countdown_start_ticks + self.countdown_seconds * 1000
		self.state = COUNTDOWN

	def draw_text_center(self, text, font, color, y_offset=0):
		"""Helper to draw centered text at vertical offset from center."""
		surface = font.render(text, True, color)
		rect = surface.get_rect(center=(WIDTH // 2, HEIGHT // 2 + y_offset))
		self.screen.blit(surface, rect)

	def draw_leaderboard_section(self, y_start=60):
		"""Draw the leaderboard section."""
		if not self.leaderboard:
			empty_text = self.font_small.render("No scores yet", True, (180, 180, 180))
			self.screen.blit(empty_text, (WIDTH//2 - empty_text.get_width()//2, y_start))
			return

		y_pos = y_start
		# Header line
		header = self.font_med.render("", True, (240, 240, 240))
		self.screen.blit(header, (WIDTH//2 - header.get_width()//2, y_pos))
		y_pos += 40

		# Leaderboard entries
		for idx, entry in enumerate(self.leaderboard[:10], 1):
			name = entry["name"]
			time_val = entry["time"]
			entry_text = f"{idx:2d}.  {name:<15} {time_val:>6.2f}s"
			entry_surf = self.font_small.render(entry_text, True, (200, 200, 200))
			self.screen.blit(entry_surf, (WIDTH//2 - entry_surf.get_width()//2, y_pos))
			y_pos += 20

	def get_layout_sections(self):
		"""Calculate layout sections using relative positioning."""
		# Layout divisions
		header_height = int(HEIGHT * 0.30)  # Top 30%
		center_height = int(HEIGHT * 0.40)  # Middle 40%
		center_y = header_height
		
		sidebar_width = int(WIDTH * 0.30)  # Right 30%
		content_width = WIDTH - sidebar_width
		sidebar_x = content_width
		
		# Padding
		padding = int(WIDTH * 0.04)
		
		return {
			'header_height': header_height,
			'center_y': center_y,
			'center_height': center_height,
			'sidebar_x': sidebar_x,
			'sidebar_width': sidebar_width,
			'content_width': content_width,
			'padding': padding,
		}

	def draw_leaderboard_box(self):
		"""Draw the leaderboard in a box on the right side using layout grid."""
		layout = self.get_layout_sections()
		
		# Box dimensions - fit in right sidebar
		box_width = (layout['sidebar_width'] - (layout['padding'] * 2))*1.4
		box_height = HEIGHT - layout['padding'] * 3
		box_x = layout['sidebar_x'] + layout['padding'] - 60
		box_y = layout['padding']

		# Draw box border
		pygame.draw.rect(self.screen, (100, 100, 120), (box_x, box_y, box_width, box_height), 2, border_radius=8)

		# Draw box background
		box_surface = pygame.Surface((box_width, box_height), pygame.SRCALPHA)
		box_surface.fill((30, 30, 50, 180))
		self.screen.blit(box_surface, (box_x, box_y))

		# Title
		title = self.font_med.render("Top Players", True, (240, 240, 240))
		title_x = box_x + (box_width - title.get_width()) // 2
		self.screen.blit(title, (title_x, box_y + layout['padding']))

		if not self.leaderboard:
			empty_text = self.font_small.render("No scores yet", True, (180, 180, 180))
			empty_x = box_x + (box_width - empty_text.get_width()) // 2
			self.screen.blit(empty_text, (empty_x, box_y + box_height // 2))
			return

		# Leaderboard entries
		entry_spacing = int((box_height - layout['padding'] * 2) / 20)
		y_pos = box_y + layout['padding'] + 40
		
		for idx, entry in enumerate(self.leaderboard[:6], 1):
			name = entry["name"]
			time_val = entry["time"]
			# Shortened format to fit in box
			entry_text = f"{idx}. {name[:12]:<12} {time_val:>5.1f}s"
			entry_surf = self.font_small.render(entry_text, True, (200, 200, 200))
			entry_x = box_x + (box_width - entry_surf.get_width()) // 2
			self.screen.blit(entry_surf, (entry_x, y_pos))
			y_pos += entry_spacing

	def draw(self):
		"""Render the current frame depending on game state."""
		self.screen.fill((30, 30, 40))  # dark background
		current_ticks = pygame.time.get_ticks()

		# Title
		title = self.font_med.render("WordRush", True, (220, 220, 220))
		self.screen.blit(title, (20, 20))

		# Show state-specific UI
		if self.state == START_MENU:
			# Get layout sections
			layout = self.get_layout_sections()
			
			# Header area - title on left side
			title_y = layout['padding'] + layout['header_height'] // 3
			large_title = self.font_large.render("WordRush", True, (240, 240, 240))
			self.screen.blit(large_title, (layout['padding'] * 2, title_y))
			
			# Center action area - START button and hints
			center_content_height = layout['center_height']
			center_mid = layout['center_y'] + center_content_height // 2
			
			# START button
			btn_width = int(layout['content_width'] * 0.25)
			btn_height = int(center_content_height * 0.35)
			btn_x = (layout['content_width'] - btn_width) // 2
			btn_y = center_mid - btn_height // 2
			
			btn_rect = pygame.Rect(btn_x, btn_y, btn_width, btn_height)
			pygame.draw.rect(self.screen, (255, 255, 255), btn_rect, border_radius=8)
			pygame.draw.rect(self.screen, (40, 40, 50), btn_rect.inflate(-6, -6), border_radius=8)
			label = self.font_med.render("START", True, (255, 255, 255))
			self.screen.blit(label, (btn_rect.centerx - label.get_width()//2, btn_rect.centery - label.get_height()//2))
			
			# Instruction below button
			hint = self.font_small.render("Press Enter or click Start", True, (180, 180, 180))
			hint_y = btn_y + btn_height + int(center_content_height * 0.08)
			self.screen.blit(hint, (layout['content_width']//2 - hint.get_width()//2, hint_y))
			
			# Expose rect for click handling
			self.start_button_rect = btn_rect
			
			# Display leaderboard box on right side
			self.draw_leaderboard_box()
			
			# Footer help text
			sub = self.font_small.render("Press Esc to quit", True, (140, 140, 140))
			self.screen.blit(sub, (layout['padding'], HEIGHT - layout['padding'] - 10))
			pygame.display.flip()
			return

		if self.state == NAME_INPUT:
			# Name input screen
			self.draw_text_center("Enter Your Name", self.font_large, (240, 240, 240), y_offset=-80)
			
			# Input box background
			box_rect = pygame.Rect(WIDTH//2 - 250//2, HEIGHT//2 - 10, 250, 44)
			pygame.draw.rect(self.screen, (255, 255, 255), box_rect, border_radius=6)
			pygame.draw.rect(self.screen, (40, 40, 50), box_rect.inflate(-6, -6), border_radius=6)
			
			# Render typed name
			name_surf = self.font_med.render(self.player_name, True, (255, 255, 255))
			self.screen.blit(name_surf, (box_rect.x + 10, box_rect.y + 6))
			
			# Instruction
			hint = self.font_small.render("Press Enter to continue", True, (180, 180, 180))
			self.screen.blit(hint, (WIDTH//2 - hint.get_width()//2, HEIGHT//2 + 80))
			
			sub = self.font_small.render("Press Esc to quit", True, (140, 140, 140))
			self.screen.blit(sub, (20, HEIGHT - 30))
			pygame.display.flip()
			return

		if self.state == LEADERBOARD:
			# Leaderboard screen before game starts
			self.draw_text_center("Top Players", self.font_large, (240, 240, 240), y_offset=-150)
			self.draw_leaderboard_section(y_start=200)
			
			hint = self.font_small.render("Press any key to start game", True, (180, 180, 180))
			self.screen.blit(hint, (WIDTH//2 - hint.get_width()//2, HEIGHT - 50))
			
			sub = self.font_small.render("Press Esc to quit", True, (140, 140, 140))
			self.screen.blit(sub, (20, HEIGHT - 30))
			pygame.display.flip()
			return

		if self.state == COUNTDOWN:
			# Render countdown number
			remaining_ms = max(0, self.countdown_deadline - current_ticks)
			secs = max(0, (remaining_ms + 999) // 1000)
			self.draw_text_center(str(secs), self.font_large, (240, 240, 240), y_offset=-20)
			msg = self.font_med.render("Get ready...", True, (200, 200, 200))
			self.screen.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT//2 + 100))
			pygame.display.flip()
			return

		if self.state == LETTER_PHASE:
			# Current jumbled letter
			letter = self.jumbled_letters[self.current_index]
			self.draw_text_center(letter.upper(), self.font_large, (240, 240, 240), y_offset=-20)

			# Player name display
			player_text = self.font_small.render(f"Player: {self.player_name}", True, (180, 180, 180))
			self.screen.blit(player_text, (20, 60))

			# Remaining time for current letter (in seconds with 2 decimals)
			remaining_ms = max(0, self.letter_deadline - current_ticks)
			time_text = f"Time: {remaining_ms/1000:.2f}s"
			time_surf = self.font_med.render(time_text, True, (200, 200, 200))
			self.screen.blit(time_surf, (WIDTH//2 - time_surf.get_width()//2, HEIGHT//2 + 80))

			# Progress
			prog_text = f"Letter {self.current_index + 1} of {len(self.jumbled_letters)}"
			prog_surf = self.font_small.render(prog_text, True, (180, 180, 180))
			self.screen.blit(prog_surf, (WIDTH - 220, 30))

		elif self.state == GUESS_PHASE:
			# Instructions and input box
			instr = self.font_med.render("Type the original word and press Enter:", True, (220, 220, 220))
			self.screen.blit(instr, (WIDTH//2 - instr.get_width()//2, HEIGHT//2 - 80))

			# Player name display
			player_text = self.font_small.render(f"Player: {self.player_name}", True, (180, 180, 180))
			self.screen.blit(player_text, (20, 60))

			# Input box background
			box_rect = pygame.Rect(WIDTH//2 - 250//2, HEIGHT//2 - 10, 250, 44)
			pygame.draw.rect(self.screen, (255, 255, 255), box_rect, border_radius=6)
			pygame.draw.rect(self.screen, (40, 40, 50), box_rect.inflate(-6, -6), border_radius=6)

			# Render typed text
			input_surf = self.font_med.render(self.guess_text, True, (255, 255, 255))
			self.screen.blit(input_surf, (box_rect.x + 10, box_rect.y + 6))

			# Remaining time
			remaining_ms = max(0, self.guess_deadline - current_ticks)
			time_text = f"Time left: {remaining_ms/1000:.2f}s"
			time_surf = self.font_small.render(time_text, True, (200, 200, 200))
			self.screen.blit(time_surf, (WIDTH//2 - time_surf.get_width()//2, box_rect.y + box_rect.height + 10))

		elif self.state == WIN:
			self.draw_text_center("YOU WIN!", self.font_large, (0, 220, 0))
			msg = self.font_med.render(self.result_message, True, (200, 200, 200))
			self.screen.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT//2 + 80))
			hint = self.font_small.render("Press R to retry or N for new player", True, (180, 180, 180))
			self.screen.blit(hint, (WIDTH//2 - hint.get_width()//2, HEIGHT//2 + 120))

		elif self.state == LOSE:
			self.draw_text_center("GAME OVER", self.font_large, (220, 30, 30))
			msg = self.font_med.render(self.result_message, True, (200, 200, 200))
			self.screen.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT//2 + 80))
			hint = self.font_small.render("Press R to retry or N for new player", True, (180, 180, 180))
			self.screen.blit(hint, (WIDTH//2 - hint.get_width()//2, HEIGHT//2 + 120))

		# Feedback flash for correct/incorrect input
		if self.feedback_color and current_ticks < self.feedback_end:
			# Draw translucent overlay
			overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
			overlay.fill((*self.feedback_color, 60))
			self.screen.blit(overlay, (0, 0))
		else:
			self.feedback_color = None

		help_text = self.font_small.render("ESC: Quit | R: Retry | N: New Player", True, (150, 150, 150))
		self.screen.blit(help_text, (20, HEIGHT - 30))

		pygame.display.flip()


def main():
	game = Game()
	game.run()


if __name__ == "__main__":
	main()

