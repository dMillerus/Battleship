"""Menu rendering for Battleship."""

from typing import List, Tuple, Optional, Callable
import pygame
from ..utils.constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, COLOR_BACKGROUND, COLOR_TEXT,
    COLOR_MENU_BG, COLOR_MENU_HOVER, COLOR_BUTTON, COLOR_BUTTON_HOVER,
    FONT_SIZE_TITLE, FONT_SIZE_MENU, FONT_SIZE_MEDIUM, FONT_SIZE_LARGE
)


class MenuItem:
    """A single menu item."""

    def __init__(self, text: str, action: Callable = None, enabled: bool = True):
        """Initialize menu item.

        Args:
            text: Display text
            action: Callback when selected
            enabled: Whether item is selectable
        """
        self.text = text
        self.action = action
        self.enabled = enabled
        self.rect = pygame.Rect(0, 0, 0, 0)


class MenuView:
    """Renders menus and handles menu navigation."""

    def __init__(self, font_manager, sound_manager):
        """Initialize menu view.

        Args:
            font_manager: FontManager for text rendering
            sound_manager: SoundManager for menu sounds
        """
        self._font_manager = font_manager
        self._sound_manager = sound_manager
        self._items: List[MenuItem] = []
        self._selected_index = 0
        self._title = ""
        self._subtitle = ""

    def set_menu(self, title: str, items: List[MenuItem], subtitle: str = ""):
        """Set menu items.

        Args:
            title: Menu title
            items: List of MenuItems
            subtitle: Optional subtitle
        """
        self._title = title
        self._subtitle = subtitle
        self._items = items
        self._selected_index = 0

        # Find first enabled item
        for i, item in enumerate(self._items):
            if item.enabled:
                self._selected_index = i
                break

    def move_selection(self, direction: int):
        """Move selection up or down.

        Args:
            direction: -1 for up, 1 for down
        """
        if not self._items:
            return

        original = self._selected_index
        self._selected_index = (self._selected_index + direction) % len(self._items)

        # Skip disabled items
        attempts = 0
        while not self._items[self._selected_index].enabled and attempts < len(self._items):
            self._selected_index = (self._selected_index + direction) % len(self._items)
            attempts += 1

        if self._selected_index != original:
            self._sound_manager.play(self._sound_manager.MENU_SELECT)

    def select_current(self) -> bool:
        """Select the current menu item.

        Returns:
            True if an action was executed
        """
        if not self._items:
            return False

        item = self._items[self._selected_index]
        if item.enabled and item.action:
            self._sound_manager.play(self._sound_manager.MENU_SELECT)
            item.action()
            return True
        return False

    def handle_mouse_move(self, pos: Tuple[int, int]):
        """Handle mouse movement.

        Args:
            pos: Mouse position
        """
        for i, item in enumerate(self._items):
            if item.enabled and item.rect.collidepoint(pos):
                if self._selected_index != i:
                    self._selected_index = i

    def handle_click(self, pos: Tuple[int, int]) -> bool:
        """Handle mouse click.

        Args:
            pos: Click position

        Returns:
            True if an item was clicked
        """
        for i, item in enumerate(self._items):
            if item.enabled and item.rect.collidepoint(pos):
                self._selected_index = i
                return self.select_current()
        return False

    def draw(self, surface: pygame.Surface):
        """Draw the menu.

        Args:
            surface: Surface to draw on
        """
        # Draw background
        surface.fill(COLOR_MENU_BG)

        # Draw title
        if self._title:
            title_surface = self._font_manager.render_text(
                self._title, FONT_SIZE_TITLE, COLOR_TEXT, bold=True
            )
            if title_surface:
                x = (WINDOW_WIDTH - title_surface.get_width()) // 2
                surface.blit(title_surface, (x, 80))

        # Draw subtitle
        if self._subtitle:
            sub_surface = self._font_manager.render_text(
                self._subtitle, FONT_SIZE_MEDIUM, (150, 150, 150)
            )
            if sub_surface:
                x = (WINDOW_WIDTH - sub_surface.get_width()) // 2
                surface.blit(sub_surface, (x, 140))

        # Draw menu items
        start_y = 250
        item_height = 60
        item_width = 300

        for i, item in enumerate(self._items):
            x = (WINDOW_WIDTH - item_width) // 2
            y = start_y + i * item_height

            # Update item rect for mouse detection
            item.rect = pygame.Rect(x, y, item_width, item_height - 10)

            # Draw button background
            if i == self._selected_index and item.enabled:
                color = COLOR_BUTTON_HOVER
                text_color = COLOR_TEXT
            elif item.enabled:
                color = COLOR_BUTTON
                text_color = COLOR_TEXT
            else:
                color = (30, 30, 30)
                text_color = (80, 80, 80)

            pygame.draw.rect(surface, color, item.rect, border_radius=5)

            # Draw selection indicator
            if i == self._selected_index and item.enabled:
                pygame.draw.rect(surface, COLOR_MENU_HOVER, item.rect, 2, border_radius=5)

            # Draw text
            text_surface = self._font_manager.render_text(
                item.text, FONT_SIZE_MENU, text_color
            )
            if text_surface:
                text_x = x + (item_width - text_surface.get_width()) // 2
                text_y = y + (item_height - 10 - text_surface.get_height()) // 2
                surface.blit(text_surface, (text_x, text_y))

    def draw_rules_screen(self, surface: pygame.Surface):
        """Draw the how to play screen.

        Args:
            surface: Surface to draw on
        """
        surface.fill(COLOR_MENU_BG)

        # Title
        title = self._font_manager.render_text(
            "How to Play", FONT_SIZE_TITLE, COLOR_TEXT, bold=True
        )
        if title:
            x = (WINDOW_WIDTH - title.get_width()) // 2
            surface.blit(title, (x, 40))

        # Rules text
        rules = [
            "OBJECTIVE",
            "Sink all of your opponent's ships before they sink yours!",
            "",
            "SETUP",
            "- Each player places 5 ships on their 10x10 grid",
            "- Ships: Carrier (5), Battleship (4), Cruiser (3), Submarine (3), Destroyer (2)",
            "- Ships cannot overlap or extend beyond the grid",
            "- Press R or right-click to rotate ships during placement",
            "",
            "GAMEPLAY",
            "- Players take turns firing at coordinates on the opponent's grid",
            "- Click on the target grid to fire",
            "- HIT: Red marker - you hit part of a ship",
            "- MISS: White marker - you hit water",
            "- When all squares of a ship are hit, it sinks",
            "",
            "WINNING",
            "- The first player to sink all 5 enemy ships wins!",
            "",
            "CONTROLS",
            "- Left Click: Select/Fire",
            "- R / Right Click: Rotate ship",
            "- ESC: Pause menu",
        ]

        y = 100
        for line in rules:
            if line.isupper() and line:
                # Section header
                text = self._font_manager.render_text(
                    line, FONT_SIZE_MEDIUM, COLOR_MENU_HOVER, bold=True
                )
            else:
                text = self._font_manager.render_text(
                    line, FONT_SIZE_MEDIUM - 2, COLOR_TEXT
                )

            if text:
                surface.blit(text, (80, y))
            y += 25

        # Back instruction
        back_text = self._font_manager.render_text(
            "Press ESC or click to return", FONT_SIZE_MEDIUM, (150, 150, 150)
        )
        if back_text:
            x = (WINDOW_WIDTH - back_text.get_width()) // 2
            surface.blit(back_text, (x, WINDOW_HEIGHT - 50))

    def draw_options_screen(self, surface: pygame.Surface, sound_enabled: bool,
                            volume: float):
        """Draw the options screen.

        Args:
            surface: Surface to draw on
            sound_enabled: Current sound state
            volume: Current volume level (0-1)
        """
        surface.fill(COLOR_MENU_BG)

        # Title
        title = self._font_manager.render_text(
            "Options", FONT_SIZE_TITLE, COLOR_TEXT, bold=True
        )
        if title:
            x = (WINDOW_WIDTH - title.get_width()) // 2
            surface.blit(title, (x, 80))

        # Sound toggle
        sound_text = f"Sound: {'ON' if sound_enabled else 'OFF'}"
        self._draw_option_item(surface, sound_text, 200, self._selected_index == 0)

        # Volume slider (simplified)
        vol_text = f"Volume: {int(volume * 100)}%"
        self._draw_option_item(surface, vol_text, 280, self._selected_index == 1)

        # Back button
        self._draw_option_item(surface, "Back", 400, self._selected_index == 2)

        # Update item rects for mouse detection
        item_width = 300
        x = (WINDOW_WIDTH - item_width) // 2
        if len(self._items) >= 3:
            self._items[0].rect = pygame.Rect(x, 200, item_width, 50)
            self._items[1].rect = pygame.Rect(x, 280, item_width, 50)
            self._items[2].rect = pygame.Rect(x, 400, item_width, 50)

    def _draw_option_item(self, surface: pygame.Surface, text: str,
                          y: int, selected: bool):
        """Draw an option item."""
        item_width = 300
        x = (WINDOW_WIDTH - item_width) // 2

        rect = pygame.Rect(x, y, item_width, 50)

        if selected:
            pygame.draw.rect(surface, COLOR_BUTTON_HOVER, rect, border_radius=5)
            pygame.draw.rect(surface, COLOR_MENU_HOVER, rect, 2, border_radius=5)
        else:
            pygame.draw.rect(surface, COLOR_BUTTON, rect, border_radius=5)

        text_surface = self._font_manager.render_text(
            text, FONT_SIZE_MENU, COLOR_TEXT
        )
        if text_surface:
            text_x = x + (item_width - text_surface.get_width()) // 2
            text_y = y + (50 - text_surface.get_height()) // 2
            surface.blit(text_surface, (text_x, text_y))
