"""Grid rendering for Battleship."""

from typing import List, Tuple, Optional
import pygame
from ..models.board import GameBoard
from ..models.cell import CellState
from ..models.coordinate import Coordinate
from ..models.ship import Ship
from ..utils.constants import (
    GRID_SIZE, CELL_SIZE, COLOR_WATER, COLOR_SHIP, COLOR_HIT,
    COLOR_MISS, COLOR_GRID_LINE, COLOR_VALID, COLOR_INVALID,
    COLOR_HOVER, COLOR_SUNK, COLOR_TEXT, COLUMN_LABELS,
    FONT_SIZE_SMALL
)


class GridView:
    """Renders the game grid."""

    def __init__(self, font_manager):
        """Initialize grid view.

        Args:
            font_manager: FontManager for text rendering
        """
        self._font_manager = font_manager
        self._hover_coord: Optional[Coordinate] = None
        self._preview_coords: List[Coordinate] = []
        self._preview_valid = True
        self._animation_frame = 0

    def set_hover(self, coord: Optional[Coordinate]):
        """Set the currently hovered coordinate.

        Args:
            coord: Coordinate being hovered, or None
        """
        self._hover_coord = coord

    def set_placement_preview(self, coords: List[Coordinate], valid: bool):
        """Set ship placement preview.

        Args:
            coords: List of coordinates for ship placement preview
            valid: Whether the placement is valid
        """
        self._preview_coords = coords
        self._preview_valid = valid

    def clear_preview(self):
        """Clear placement preview."""
        self._preview_coords = []

    def update(self, dt: float):
        """Update animations.

        Args:
            dt: Delta time in seconds
        """
        self._animation_frame = (self._animation_frame + 1) % 60

    def draw(self, surface: pygame.Surface, board: GameBoard,
             x: int, y: int, hide_ships: bool = False,
             show_labels: bool = True, title: str = None):
        """Draw the game grid.

        Args:
            surface: Surface to draw on
            board: GameBoard to render
            x: X offset for grid
            y: Y offset for grid
            hide_ships: If True, don't show ship positions
            show_labels: If True, show column/row labels
            title: Optional title above grid
        """
        # Draw title
        if title:
            title_surface = self._font_manager.render_text(
                title, FONT_SIZE_SMALL + 4, COLOR_TEXT, bold=True
            )
            if title_surface:
                title_x = x + (GRID_SIZE * CELL_SIZE - title_surface.get_width()) // 2
                surface.blit(title_surface, (title_x, y - 25))

        # Draw labels
        if show_labels:
            self._draw_labels(surface, x, y)

        # Draw cells
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                coord = Coordinate(col, row)
                cell = board.get_cell(coord)
                cell_x = x + col * CELL_SIZE
                cell_y = y + row * CELL_SIZE

                self._draw_cell(surface, cell_x, cell_y, cell, hide_ships, coord, board)

        # Draw grid lines
        self._draw_grid_lines(surface, x, y)

        # Draw placement preview
        if self._preview_coords:
            self._draw_preview(surface, x, y)

        # Draw hover highlight
        if self._hover_coord and self._hover_coord.is_valid():
            self._draw_hover(surface, x, y)

    def _draw_labels(self, surface: pygame.Surface, x: int, y: int):
        """Draw column and row labels."""
        # Column labels (A-J)
        for col in range(GRID_SIZE):
            label = self._font_manager.render_text(
                COLUMN_LABELS[col], FONT_SIZE_SMALL, COLOR_TEXT
            )
            if label:
                label_x = x + col * CELL_SIZE + (CELL_SIZE - label.get_width()) // 2
                surface.blit(label, (label_x, y - 18))

        # Row labels (1-10)
        for row in range(GRID_SIZE):
            label = self._font_manager.render_text(
                str(row + 1), FONT_SIZE_SMALL, COLOR_TEXT
            )
            if label:
                label_y = y + row * CELL_SIZE + (CELL_SIZE - label.get_height()) // 2
                surface.blit(label, (x - 20, label_y))

    def _draw_cell(self, surface: pygame.Surface, x: int, y: int,
                   cell, hide_ships: bool, coord: Coordinate, board: GameBoard):
        """Draw a single cell."""
        rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)

        # Determine cell color
        state = cell.state if cell else CellState.EMPTY

        if state == CellState.HIT:
            # Check if ship is sunk
            ship = board.get_ship_at(coord)
            if ship and ship.is_sunk():
                color = COLOR_SUNK
            else:
                color = COLOR_HIT
        elif state == CellState.MISS:
            color = COLOR_WATER  # Base color, marker drawn separately
        elif state == CellState.SHIP and not hide_ships:
            color = COLOR_SHIP
        else:
            color = COLOR_WATER

        pygame.draw.rect(surface, color, rect)

        # Draw markers for hits and misses
        if state == CellState.HIT:
            self._draw_hit_marker(surface, x, y)
        elif state == CellState.MISS:
            self._draw_miss_marker(surface, x, y)

    def _draw_hit_marker(self, surface: pygame.Surface, x: int, y: int):
        """Draw hit marker (X)."""
        margin = 8
        pygame.draw.line(surface, (200, 200, 200),
                        (x + margin, y + margin),
                        (x + CELL_SIZE - margin, y + CELL_SIZE - margin), 3)
        pygame.draw.line(surface, (200, 200, 200),
                        (x + CELL_SIZE - margin, y + margin),
                        (x + margin, y + CELL_SIZE - margin), 3)

    def _draw_miss_marker(self, surface: pygame.Surface, x: int, y: int):
        """Draw miss marker (white dot)."""
        center = (x + CELL_SIZE // 2, y + CELL_SIZE // 2)
        pygame.draw.circle(surface, COLOR_MISS, center, CELL_SIZE // 4)

    def _draw_grid_lines(self, surface: pygame.Surface, x: int, y: int):
        """Draw grid lines."""
        for i in range(GRID_SIZE + 1):
            # Vertical lines
            pygame.draw.line(surface, COLOR_GRID_LINE,
                           (x + i * CELL_SIZE, y),
                           (x + i * CELL_SIZE, y + GRID_SIZE * CELL_SIZE))
            # Horizontal lines
            pygame.draw.line(surface, COLOR_GRID_LINE,
                           (x, y + i * CELL_SIZE),
                           (x + GRID_SIZE * CELL_SIZE, y + i * CELL_SIZE))

    def _draw_preview(self, surface: pygame.Surface, x: int, y: int):
        """Draw ship placement preview."""
        color = COLOR_VALID if self._preview_valid else COLOR_INVALID

        for coord in self._preview_coords:
            if coord.is_valid():
                rect = pygame.Rect(
                    x + coord.col * CELL_SIZE + 2,
                    y + coord.row * CELL_SIZE + 2,
                    CELL_SIZE - 4,
                    CELL_SIZE - 4
                )
                # Draw with transparency effect
                preview_surface = pygame.Surface((CELL_SIZE - 4, CELL_SIZE - 4))
                preview_surface.fill(color)
                preview_surface.set_alpha(128)
                surface.blit(preview_surface, rect.topleft)
                pygame.draw.rect(surface, color, rect, 2)

    def _draw_hover(self, surface: pygame.Surface, x: int, y: int):
        """Draw hover highlight."""
        if not self._hover_coord:
            return

        # Pulsing effect
        alpha = 100 + int(50 * (1 + pygame.math.Vector2(1, 0).rotate(self._animation_frame * 6).x))

        rect = pygame.Rect(
            x + self._hover_coord.col * CELL_SIZE,
            y + self._hover_coord.row * CELL_SIZE,
            CELL_SIZE,
            CELL_SIZE
        )

        hover_surface = pygame.Surface((CELL_SIZE, CELL_SIZE))
        hover_surface.fill(COLOR_HOVER)
        hover_surface.set_alpha(alpha)
        surface.blit(hover_surface, rect.topleft)
        pygame.draw.rect(surface, COLOR_HOVER, rect, 2)

    def screen_to_grid(self, screen_x: int, screen_y: int,
                       grid_x: int, grid_y: int) -> Optional[Coordinate]:
        """Convert screen coordinates to grid coordinate.

        Args:
            screen_x: Screen X position
            screen_y: Screen Y position
            grid_x: Grid X offset
            grid_y: Grid Y offset

        Returns:
            Coordinate if within grid, None otherwise
        """
        rel_x = screen_x - grid_x
        rel_y = screen_y - grid_y

        if rel_x < 0 or rel_y < 0:
            return None

        col = rel_x // CELL_SIZE
        row = rel_y // CELL_SIZE

        coord = Coordinate(col, row)
        return coord if coord.is_valid() else None
