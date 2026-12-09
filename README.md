# Reflex Word Guess

A fast-paced word guessing game built with Pygame that tests both your reflexes and your vocabulary!

## Game Overview

**Reflex Word Guess** combines quick reflexes with word knowledge. The game presents you with letters from a hidden word in a jumbled order. You must type each letter correctly within a tight time limit, then guess the original word before time runs out.

## How to Play

### Game Flow

1. **Start Menu** – Click the "START" button or press Enter/Space to begin
2. **Countdown** – 3-second countdown to prepare before the round starts
3. **Letter Phase** – Letters appear one by one in shuffled order
   - You have **1.1 seconds** to type each letter correctly
   - Type the correct letter to advance to the next one
   - Wrong letter = Game Over
4. **Guess Phase** – After all letters are entered correctly
   - You have **10 seconds** to type the original word
   - Press Enter to submit your guess
   - Correct word = Win! | Wrong word = Game Over

### Controls

| Key / Action | Purpose |
|---|---|
| **Enter** or **Space** | Start the game from menu |
| **Click "START"** | Start the game from menu |
| **Letter Keys (A-Z)** | Type letters during Letter Phase |
| **Backspace** | Delete last character during Guess Phase |
| **Enter** | Submit your guess during Guess Phase |
| **R** | Restart after winning or losing |
| **Esc** | Quit the game |

## Requirements

- Python 3.7 or higher
- Pygame 2.0 or higher

## Installation

### 1. Install Python Dependencies

```bash
pip install pygame
```

### 2. Verify Installation

```bash
python -c "import pygame; print(pygame.ver)"
```

## Running the Game

Navigate to the game directory and run:

```bash
python game.py
```

The game window will open at **800x600 resolution**.

## Game Mechanics

### Letter Phase
- Each letter is displayed in **JUMBLED order**
- You must type the correct letter within the time limit
- The jumbled order ensures the word is not obvious
- Progress indicator shows "Letter X of Y"
- Time remaining displays in real-time

### Guess Phase
- The jumbled letters are no longer displayed
- You must recall and type the **original word** (before jumbling)
- 10 seconds to type and submit your guess
- Backspace available to correct typos
- Guess is case-insensitive

### Feedback
- **Green flash** – Correct letter typed
- **Red flash** – Wrong key pressed (instant loss)
- **Messages** – Clear feedback on win/loss conditions

## Tips & Strategy

1. **Pay close attention** during the jumble – the same letters appear one by one
2. **Memorize patterns** – noticing letter sequences helps you recall the word
3. **Quick fingers** – you have limited time per letter
4. **Typeahead** – if you recognize the word early, have it ready for the guess phase
5. **Practice** – faster reflexes and word recognition develop over time

## Game States

| State | Description |
|---|---|
| **START_MENU** | Initial menu with Start button |
| **COUNTDOWN** | 3-second countdown before round begins |
| **LETTER_PHASE** | Player must type each jumbled letter correctly |
| **GUESS_PHASE** | Player has time to guess the original word |
| **WIN** | Player guessed correctly – press R to play again |
| **LOSE** | Wrong letter or incorrect guess – press R to retry |

## Word List

The game includes 25+ common English words covering various categories:
- Animals: `dragon`, `banana`
- Objects: `guitar`, `keyboard`, `camera`, `bottle`, `coffee`
- Places: `garden`, `forest`, `island`, `mountain`, `river`, `castle`
- Concepts: `puzzle`, `planet`, `window`, `breeze`, `light`
- Seasons: `summer`, `winter`, `autumn`, `spring`

You can easily add more words by editing the `load_word_list()` function in `game.py`.

## Customization

### Adjust Timing

Edit these constants in `game.py`:

```python
LETTER_DISPLAY_MS = 1100  # Time per letter (milliseconds)
GUESS_PHASE_MS = 10000    # Time for guessing (milliseconds)
```

### Change Game Window Size

```python
WIDTH, HEIGHT = 1024, 768  # Modify these values
```

### Add More Words

```python
def load_word_list():
    return [
        "python", "apple", "banana",
        "your", "new", "words", "here"
    ]
```

## Troubleshooting

### Game won't start
- Ensure Pygame is installed: `pip install pygame`
- Check Python version (3.7+): `python --version`

### Display issues
- Try adjusting screen resolution in the code
- Ensure your monitor supports 800x600

### Input lag
- Close unnecessary applications
- Reduce background processes

## Future Enhancements

Possible improvements for future versions:
- [ ] Difficulty levels (easy/medium/hard timing)
- [ ] Leaderboard / High scores
- [ ] Sound effects and music
- [ ] Multiplayer mode
- [ ] Custom word lists
- [ ] Settings menu
- [ ] Power-ups and bonuses
- [ ] Animation effects

## License

This project is open source and free to use and modify.

## Credits

Created with **Pygame** – A Python game development library.

---

**Enjoy the challenge!!** 🎮⚡
