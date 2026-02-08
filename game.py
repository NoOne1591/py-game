"""
Reflex + Word-Guessing Game using Pygame

How to play:
"""

import pygame
import random
import sys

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

# Timing (milliseconds)
LETTER_DISPLAY_MS = 5000  # 0.5 seconds per letter
GUESS_PHASE_MS = 10000    # 5 seconds to guess the word


def load_word_list():
	"""Return a small predefined list of English words."""
	# Keep words simple and varied; you can extend this list.
	return [
		"python", "apple", "banana", "orange", "guitar", "puzzle",
		"rocket", "dragon", "castle", "flower", "planet", "garden",
		"window", "mountain", "river", "forest", "island", "banana",
		"keyboard", "monitor", "coffee", "bottle", "camera",
		"summer", "winter", "autumn", "spring", "breeze", "light",
	]


def jumble_word(word):
	"""Return a shuffled list of characters for the given word."""
	letters = list(word)
	# Shuffle until different ordering (if possible)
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
		pygame.display.set_caption("Reflex Word Guess")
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

		# Show start menu on launch
		self.state = START_MENU

	def reset_game(self):
		"""Initialize game state for a new round."""
		self.state = LETTER_PHASE
		self.original_word = random.choice(self.words)
		self.jumbled_letters = jumble_word(self.original_word)
		self.current_index = 0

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

					# Restart after win/lose -> return to start menu
					if self.state in (WIN, LOSE):
						if event.key == pygame.K_r:
							self.state = START_MENU
						continue

					# Start menu key handling
					if self.state == START_MENU:
						if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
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
							self.start_countdown()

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
		if event.key == pygame.K_BACKSPACE:
			self.guess_text = self.guess_text[:-1]
		elif event.key == pygame.K_RETURN or event.key == pygame.K_KP_ENTER:
			# Submit guess immediately
			if self.guess_text.strip().lower() == self.original_word.lower():
				self.state = WIN
				self.result_message = "Correct! You win."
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

	def draw(self):
		"""Render the current frame depending on game state."""
		self.screen.fill((30, 30, 40))  # dark background
		current_ticks = pygame.time.get_ticks()

		# Title
		title = self.font_med.render("Reflex Word Guess", True, (220, 220, 220))
		self.screen.blit(title, (20, 20))

		# Show state-specific UI
		if self.state == START_MENU:
			# Title and start button
			self.draw_text_center("Reflex Word Guess", self.font_large, (240, 240, 240), y_offset=-100)
			w, h = 200, 64
			btn_rect = pygame.Rect(WIDTH//2 - w//2, HEIGHT//2 - h//2, w, h)
			pygame.draw.rect(self.screen, (255, 255, 255), btn_rect, border_radius=8)
			pygame.draw.rect(self.screen, (40, 40, 50), btn_rect.inflate(-6, -6), border_radius=8)
			label = self.font_med.render("START", True, (255, 255, 255))
			self.screen.blit(label, (btn_rect.centerx - label.get_width()//2, btn_rect.centery - label.get_height()//2))
			# Instruction
			hint = self.font_small.render("Press Enter or click Start", True, (180, 180, 180))
			self.screen.blit(hint, (WIDTH//2 - hint.get_width()//2, HEIGHT//2 + h//2 + 12))
			# Expose rect for click handling
			self.start_button_rect = btn_rect
			# Short help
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
			hint = self.font_small.render("Press R to play again or Esc to quit", True, (180, 180, 180))
			self.screen.blit(hint, (WIDTH//2 - hint.get_width()//2, HEIGHT//2 + 120))

		elif self.state == LOSE:
			self.draw_text_center("GAME OVER", self.font_large, (220, 30, 30))
			msg = self.font_med.render(self.result_message, True, (200, 200, 200))
			self.screen.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT//2 + 80))
			hint = self.font_small.render("Press R to try again or Esc to quit", True, (180, 180, 180))
			self.screen.blit(hint, (WIDTH//2 - hint.get_width()//2, HEIGHT//2 + 120))

		# Feedback flash for correct/incorrect input
		if self.feedback_color and current_ticks < self.feedback_end:
			# Draw translucent overlay
			overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
			overlay.fill((*self.feedback_color, 60))
			self.screen.blit(overlay, (0, 0))
		else:
			self.feedback_color = None

		# Small help text at bottom
		help_text = self.font_small.render("ESC: Quit | R: Restart after result", True, (150, 150, 150))
		self.screen.blit(help_text, (20, HEIGHT - 30))

		pygame.display.flip()


def main():
	game = Game()
	game.run()


if __name__ == "__main__":
	main()

