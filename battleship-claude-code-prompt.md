# Claude Code Prompt: Battleship Game Implementation

## Project Overview

Build a complete, playable Battleship game based on the provided Software Design Document (SDD). The game must run on Linux and macOS with intuitive controls, accessible rules, a basic menu system, and sound effects.

---

## Technology Decisions & Rationale

### Primary Framework: Pygame 2.x

**Decision**: Use Pygame as the core game framework.

**Rationale**:
- Mature library (since 2000) with extensive documentation and community support
- Native cross-platform support for Linux and macOS without special dependencies
- No OpenGL requirements (unlike Arcade which requires OpenGL 3.3+)
- Built-in sound mixer supporting WAV and OGG formats
- Simpler deployment with pip installation
- Sufficient for 2D board game rendering requirements
- Performance exceeds SDD requirements (<50ms grid rendering, <100ms attack processing)

### Sound System: Pygame Mixer

**Decision**: Use pygame.mixer for all audio.

**Rationale**:
- Integrated with Pygame, no additional dependencies
- Cross-platform audio abstraction over SDL_mixer
- Supports background music and simultaneous sound effects
- WAV format for maximum compatibility

### Font Strategy: Roboto (Bundled) + System Fallback

**Decision**: Bundle Roboto font family, fall back to system fonts if unavailable.

**Rationale**:
- Roboto is Apache 2.0 licensed (free for any use)
- Clean, readable at various sizes
- Available from Google Fonts
- Professional appearance suitable for naval/military theme

### Sound Assets: OpenGameArt CC0

**Decision**: Source sounds from OpenGameArt under CC0 license.

**Rationale**:
- No attribution required (CC0/Public Domain)
- "Tiny Naval Battle Sounds Set" provides naval-themed explosion sounds
- "40 CC0 water/splash sounds" provides miss/splash effects
- Free for commercial and non-commercial use

---

## Implementation Requirements

### File Structure

```
battleship/
├── main.py                 # Entry point
├── requirements.txt        # Dependencies (pygame)
├── README.md              # Installation and usage instructions
├── assets/
│   ├── fonts/
│   │   └── Roboto-Regular.ttf
│   │   └── Roboto-Bold.ttf
│   └── sounds/
│       ├── hit.wav
│       ├── miss.wav
│       ├── sunk.wav
│       ├── menu_select.wav
│       └── victory.wav
├── src/
│   ├── __init__.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── coordinate.py   # Coordinate class (A1-J10 mapping)
│   │   ├── ship.py         # Ship class with types and sizes
│   │   ├── cell.py         # Cell class with states
│   │   ├── board.py        # GameBoard class (10x10 grid)
│   │   ├── player.py       # Player class (human/AI)
│   │   └── game_state.py   # GameState and GamePhase
│   ├── controllers/
│   │   ├── __init__.py
│   │   ├── game_controller.py    # Main game orchestration
│   │   ├── turn_manager.py       # Turn alternation logic
│   │   ├── attack_processor.py   # Hit/miss/sunk detection
│   │   └── placement_validator.py # Ship placement rules
│   ├── ai/
│   │   ├── __init__.py
│   │   ├── ai_strategy.py        # Base strategy interface
│   │   ├── random_ai.py          # Basic random AI
│   │   └── probability_ai.py     # Hunt/target AI
│   ├── views/
│   │   ├── __init__.py
│   │   ├── renderer.py           # Main pygame renderer
│   │   ├── grid_view.py          # Grid drawing
│   │   ├── menu_view.py          # Menu screens
│   │   └── hud_view.py           # Status/ship display
│   └── utils/
│       ├── __init__.py
│       ├── sound_manager.py      # Audio loading and playback
│       ├── font_manager.py       # Font loading
│       └── constants.py          # Game constants
└── tests/
    ├── __init__.py
    ├── test_coordinate.py
    ├── test_ship.py
    ├── test_board.py
    └── test_attack_processor.py
```

### Core Constants (from SDD)

```python
# Grid
GRID_SIZE = 10
CELL_SIZE = 40  # pixels

# Ships (name, size)
SHIPS = [
    ("Carrier", 5),
    ("Battleship", 4),
    ("Cruiser", 3),
    ("Submarine", 3),
    ("Destroyer", 2)
]

# Colors
COLOR_WATER = (0, 105, 148)       # Ocean blue
COLOR_SHIP = (128, 128, 128)      # Gray
COLOR_HIT = (255, 0, 0)           # Red
COLOR_MISS = (255, 255, 255)      # White
COLOR_GRID_LINE = (0, 80, 120)    # Dark blue
COLOR_BACKGROUND = (20, 40, 60)   # Dark navy
COLOR_TEXT = (255, 255, 255)      # White

# Window
WINDOW_WIDTH = 1024
WINDOW_HEIGHT = 768
FPS = 60
```

### Game States (State Machine)

Implement the following state machine per SDD Section 9.1:

```
INITIAL → SETUP → PLAYER1_TURN ↔ PLAYER2_TURN → GAME_OVER
                        ↓               ↓
                   (continues until win condition)
```

Sub-states for SETUP:
- PLACING_SHIPS_P1
- PLACING_SHIPS_P2

### Menu System Requirements

**Main Menu**:
- "New Game" → Submenu (vs AI / vs Player)
- "How to Play" → Rules screen
- "Options" → Sound on/off
- "Quit"

**In-Game Menu** (ESC key):
- "Resume"
- "Restart"
- "Main Menu"

**Visual Style**:
- Dark navy background
- White/cyan text
- Hover highlight effect
- Sound on selection

### Ship Placement Phase

**Controls**:
- Mouse click to select ship position
- R key or right-click to rotate (horizontal ↔ vertical)
- Ghost preview of ship placement
- Red tint for invalid placement, green for valid
- "Ready" button when all ships placed

**Validation** (per SDD FR-2):
- Ships within grid bounds
- No ship overlap
- Horizontal or vertical only

### Attack Phase

**Controls**:
- Mouse hover shows targeting cursor
- Left-click to attack
- Visual feedback: pulsing target indicator

**Attack Results** (per SDD):
- HIT: Red marker + explosion sound + "HIT!" text
- MISS: White marker + splash sound + "MISS" text  
- SUNK: Red marker + sunk sound + "[Ship Name] SUNK!" text
- INVALID: Error sound + shake effect

### AI Implementation

**Basic AI (Random)**:
- Select random unattacked coordinate
- Use for "Easy" difficulty

**Probability AI (Hunt/Target)**:
- Hunt mode: Use checkerboard pattern or probability distribution
- Target mode: Attack adjacent cells after a hit
- Clear target queue when ship sunk
- Use for "Normal"/"Hard" difficulty

### HUD Requirements

**Player's Ocean Grid** (left side):
- Shows own ship positions
- Shows where opponent has attacked

**Target Grid** (right side):
- Shows attacks made on opponent
- Hit/miss markers only (no ship positions visible)

**Status Panel** (bottom):
- Current turn indicator
- Ships remaining for both players (visual ship icons with X when sunk)
- Last action message
- Turn counter

### Sound Effects

| Event | Sound File | Notes |
|-------|-----------|-------|
| Menu select | menu_select.wav | Short click/beep |
| Ship placed | place.wav | Mechanical clunk |
| Attack - Hit | hit.wav | Explosion |
| Attack - Miss | miss.wav | Water splash |
| Ship sunk | sunk.wav | Longer explosion |
| Victory | victory.wav | Triumphant fanfare |
| Defeat | defeat.wav | Low tone |

**Implementation**:
- Preload all sounds at startup
- Volume control (0-100%)
- Mute toggle

### Error Handling

Implement error codes from SDD Section 10.2:
- E001: Invalid coordinate format
- E002: Coordinate out of bounds
- E003: Ship overlap detected
- E006: Coordinate already attacked

Display user-friendly messages, not error codes.

### Testing Requirements

Write unit tests for:
1. Coordinate parsing (A1 ↔ [0,0])
2. Ship placement validation
3. Attack processing logic
4. Win condition detection
5. AI move generation

Minimum 80% code coverage on model and controller layers.

---

## Implementation Order

### Phase 1: Core Models
1. Coordinate class with string conversion
2. Ship class with hit tracking
3. Cell class with state management
4. GameBoard class with grid operations
5. Unit tests for all models

### Phase 2: Game Logic
1. PlacementValidator
2. AttackProcessor  
3. TurnManager
4. GameState management
5. Unit tests for controllers

### Phase 3: Basic Rendering
1. Pygame initialization
2. Grid rendering
3. Ship rendering
4. Hit/miss markers
5. Basic mouse input

### Phase 4: Game Flow
1. State machine implementation
2. Ship placement phase
3. Attack phase
4. Win condition handling
5. Game restart

### Phase 5: AI
1. Random AI
2. Probability/Hunt-Target AI
3. AI difficulty selection

### Phase 6: Polish
1. Menu system
2. Sound integration
3. Visual effects (hover, animations)
4. Rules/How-to-Play screen
5. Options menu

### Phase 7: Packaging
1. requirements.txt
2. README with installation instructions
3. Asset bundling
4. Cross-platform testing (Linux/macOS)

---

## Quality Checklist

Before completion, verify:

- [ ] Game runs on Linux (tested)
- [ ] Game runs on macOS (tested)  
- [ ] All 5 ships can be placed for both players
- [ ] Ship placement validation works correctly
- [ ] Attacks register correctly as hit/miss/sunk
- [ ] Win condition detected when all ships sunk
- [ ] AI makes valid moves
- [ ] Probability AI uses hunt/target behavior
- [ ] All sounds play correctly
- [ ] Menu navigation works
- [ ] ESC opens in-game menu
- [ ] Rules are accessible and readable
- [ ] Game can be restarted without closing
- [ ] No crashes during normal gameplay
- [ ] Unit tests pass
- [ ] README contains clear installation instructions

---

## Asset Acquisition Instructions

### Fonts
Download Roboto from Google Fonts:
```bash
wget https://github.com/google/fonts/raw/main/apache/roboto/Roboto-Regular.ttf
wget https://github.com/google/fonts/raw/main/apache/roboto/Roboto-Bold.ttf
```

### Sounds
Download from OpenGameArt (CC0):
1. "Tiny Naval Battle Sounds Set" - https://opengameart.org/content/tiny-naval-battle-sounds-set
2. "40 CC0 water/splash sounds" - https://opengameart.org/content/40-cc0-water-splash-slime-sfx
3. "2 High Quality Explosions" - https://opengameart.org/content/2-high-quality-explosions
4. "16 button clicks" - https://opengameart.org/content/16-button-clicks

If assets cannot be downloaded, synthesize simple sounds using:
- pygame.mixer with generated waveforms
- Or use placeholder print statements for testing

---

## Execution Command

After implementation, the game should run with:

```bash
# Install dependencies
pip install pygame

# Run game
python main.py
```

Or with virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # Linux/macOS
pip install -r requirements.txt
python main.py
```

---

## Reference Documents

- Battleship SDD: `/mnt/project/battleship-software-design-document.md`
- Hasbro Official Rules (as referenced in SDD)

---

## Final Deliverables

1. Complete, runnable Battleship game
2. All source code with clear organization
3. Unit test suite
4. README.md with:
   - Installation instructions
   - How to play
   - Controls reference
   - Credits for assets
5. requirements.txt
6. Bundled assets (fonts, sounds)
