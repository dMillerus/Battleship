# Battleship

A complete, playable Battleship game built with Python and Pygame.

## Features

- **Single Player vs AI**: Play against computer opponents with three difficulty levels:
  - **Easy**: Random targeting
  - **Normal**: Hunt/target strategy with checkerboard pattern
  - **Hard**: Probability-based targeting

- **Two Player Mode**: Local multiplayer on the same computer

- **Ship Placement**:
  - Visual preview of ship placement
  - Rotate ships with R key or right-click
  - Auto-place ships with A key
  - Validation prevents invalid placements

- **Gameplay**:
  - Turn-based combat on 10x10 grids
  - Visual hit/miss markers
  - Ship sinking detection and announcement
  - Win condition tracking

- **Polish**:
  - Sound effects for all actions
  - Menu system with pause functionality
  - How to Play rules screen
  - Clean naval-themed UI

## Installation

### Requirements

- Python 3.7 or higher
- pygame 2.0 or higher

### Setup

1. Clone or download this repository

2. Create a virtual environment (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/macOS
   # or
   venv\Scripts\activate     # Windows
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the game:
   ```bash
   python main.py
   ```

## Controls

### Menu Navigation
- **Arrow Keys**: Move selection
- **Enter**: Select option
- **Mouse**: Click to select

### Ship Placement Phase
- **Left Click**: Place ship at cursor position
- **Right Click / R**: Rotate ship (horizontal/vertical)
- **A**: Auto-place remaining ships
- **ESC**: Pause menu

### Battle Phase
- **Left Click on Target Grid**: Fire at coordinate
- **ESC**: Pause menu

### Game Over
- **Enter**: Start new game
- **ESC**: Return to main menu

## Game Rules

### Objective
Sink all five of your opponent's ships before they sink yours!

### Ships
| Ship       | Size |
|------------|------|
| Carrier    | 5    |
| Battleship | 4    |
| Cruiser    | 3    |
| Submarine  | 3    |
| Destroyer  | 2    |

### Setup
1. Each player places all 5 ships on their 10x10 grid
2. Ships cannot overlap or extend beyond the grid
3. Ships can be placed horizontally or vertically

### Gameplay
1. Players take turns firing at coordinates on the enemy grid
2. **HIT** (Red): You hit part of a ship
3. **MISS** (White): You hit open water
4. When all cells of a ship are hit, it sinks
5. First player to sink all enemy ships wins!

## Project Structure

```
battleship/
├── main.py                 # Entry point
├── requirements.txt        # Dependencies
├── README.md              # This file
├── assets/
│   ├── fonts/             # Font files (optional)
│   └── sounds/            # Sound files (optional)
├── src/
│   ├── models/            # Data models (Coordinate, Ship, Board, etc.)
│   ├── controllers/       # Game logic (AttackProcessor, TurnManager, etc.)
│   ├── ai/                # AI strategies (Random, Probability-based)
│   ├── views/             # Pygame rendering (Grid, Menu, HUD)
│   └── utils/             # Utilities (Sound, Font managers, Constants)
└── tests/                 # Unit tests
```

## Running Tests

```bash
# Run all tests
python -m pytest tests/

# Run with coverage
python -m pytest tests/ --cov=src

# Run specific test file
python -m pytest tests/test_coordinate.py -v
```

## Asset Credits

### Sounds
If you want to add custom sound effects, place WAV files in `assets/sounds/`:
- `hit.wav` - Explosion sound for hits
- `miss.wav` - Water splash for misses
- `sunk.wav` - Ship sinking sound
- `menu_select.wav` - Menu click sound
- `victory.wav` - Victory fanfare
- `defeat.wav` - Defeat sound
- `place.wav` - Ship placement sound

Recommended sources (CC0/Public Domain):
- [OpenGameArt - Tiny Naval Battle Sounds](https://opengameart.org/content/tiny-naval-battle-sounds-set)
- [OpenGameArt - Water Splash Sounds](https://opengameart.org/content/40-cc0-water-splash-slime-sfx)

### Fonts
Place Roboto font files in `assets/fonts/`:
- `Roboto-Regular.ttf`
- `Roboto-Bold.ttf`

Download from [Google Fonts](https://fonts.google.com/specimen/Roboto)

The game will use system fonts as fallback if custom fonts are not available.

## License

This project is provided as-is for educational purposes.

## Troubleshooting

### No sound
- Ensure pygame mixer is properly initialized
- Check that sound files are in WAV format
- Verify volume is not muted in Options menu

### Display issues
- Ensure your display supports 1024x768 resolution
- Update pygame to the latest version: `pip install --upgrade pygame`

### Performance
- The game targets 60 FPS
- If experiencing lag, ensure no other intensive applications are running
