"""Game constants for Battleship."""

# Grid configuration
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

# Colors (RGB)
COLOR_WATER = (0, 105, 148)       # Ocean blue
COLOR_SHIP = (128, 128, 128)      # Gray
COLOR_HIT = (255, 0, 0)           # Red
COLOR_MISS = (255, 255, 255)      # White
COLOR_GRID_LINE = (0, 80, 120)    # Dark blue
COLOR_BACKGROUND = (20, 40, 60)   # Dark navy
COLOR_TEXT = (255, 255, 255)      # White
COLOR_VALID = (0, 255, 0)         # Green for valid placement
COLOR_INVALID = (255, 0, 0)       # Red for invalid placement
COLOR_HOVER = (100, 200, 255)     # Light blue for hover
COLOR_SUNK = (180, 0, 0)          # Dark red for sunk ships
COLOR_MENU_BG = (15, 30, 45)      # Darker navy for menus
COLOR_MENU_HOVER = (0, 150, 200)  # Cyan for menu hover
COLOR_BUTTON = (40, 80, 100)      # Button background
COLOR_BUTTON_HOVER = (60, 120, 150)  # Button hover

# Window configuration
WINDOW_WIDTH = 1024
WINDOW_HEIGHT = 768
FPS = 60

# Layout configuration
GRID_OFFSET_X = 50
GRID_OFFSET_Y = 100
GRID_SPACING = 80  # Space between player and target grids
TARGET_GRID_OFFSET_X = GRID_OFFSET_X + GRID_SIZE * CELL_SIZE + GRID_SPACING

# HUD configuration
HUD_HEIGHT = 80
STATUS_BAR_Y = WINDOW_HEIGHT - HUD_HEIGHT

# Font sizes
FONT_SIZE_SMALL = 14
FONT_SIZE_MEDIUM = 18
FONT_SIZE_LARGE = 24
FONT_SIZE_TITLE = 48
FONT_SIZE_MENU = 32

# Animation timing (milliseconds)
HIT_ANIMATION_DURATION = 500
MISS_ANIMATION_DURATION = 300
SUNK_ANIMATION_DURATION = 1000

# Error codes
ERROR_CODES = {
    'E001': 'Invalid coordinate format',
    'E002': 'Coordinate out of bounds',
    'E003': 'Ship overlap detected',
    'E004': 'Ship out of bounds',
    'E005': 'Invalid ship orientation',
    'E006': 'Coordinate already attacked',
    'E007': 'Not your turn',
    'E008': 'Game not in progress'
}

# Column labels (A-J)
COLUMN_LABELS = 'ABCDEFGHIJ'

# Row labels (1-10)
ROW_LABELS = [str(i) for i in range(1, GRID_SIZE + 1)]
