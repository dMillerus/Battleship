"""HUD (Heads-Up Display) rendering for Battleship."""

from typing import List, Optional
import pygame
from ..models.player import Player
from ..models.ship import Ship, ShipType
from ..models.game_state import GameState, GamePhase
from ..utils.constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, COLOR_TEXT, COLOR_BACKGROUND,
    COLOR_HIT, COLOR_SHIP, COLOR_SUNK, FONT_SIZE_MEDIUM, FONT_SIZE_LARGE,
    FONT_SIZE_SMALL, HUD_HEIGHT, STATUS_BAR_Y, SHIPS
)


class HUDView:
    """Renders the game HUD including status, ship info, and messages."""

    def __init__(self, font_manager):
        """Initialize HUD view.

        Args:
            font_manager: FontManager for text rendering
        """
        self._font_manager = font_manager
        self._message = ""
        self._message_timer = 0
        self._message_duration = 3.0  # seconds

    def set_message(self, message: str, duration: float = 3.0):
        """Set a temporary message to display.

        Args:
            message: Message text
            duration: How long to show (seconds)
        """
        self._message = message
        self._message_timer = duration
        self._message_duration = duration

    def update(self, dt: float):
        """Update HUD state.

        Args:
            dt: Delta time in seconds
        """
        if self._message_timer > 0:
            self._message_timer -= dt
            if self._message_timer <= 0:
                self._message = ""

    def draw(self, surface: pygame.Surface, game_state: GameState):
        """Draw the HUD.

        Args:
            surface: Surface to draw on
            game_state: Current game state
        """
        # Draw status bar background
        status_rect = pygame.Rect(0, STATUS_BAR_Y, WINDOW_WIDTH, HUD_HEIGHT)
        pygame.draw.rect(surface, (30, 50, 70), status_rect)
        pygame.draw.line(surface, (50, 80, 100),
                        (0, STATUS_BAR_Y), (WINDOW_WIDTH, STATUS_BAR_Y), 2)

        # Draw based on game phase
        if game_state.phase == GamePhase.SETUP:
            self._draw_setup_hud(surface, game_state)
        elif game_state.phase == GamePhase.PLAYING:
            self._draw_playing_hud(surface, game_state)
        elif game_state.phase == GamePhase.GAME_OVER:
            self._draw_game_over_hud(surface, game_state)

        # Draw message if active
        if self._message:
            self._draw_message(surface)

    def _draw_setup_hud(self, surface: pygame.Surface, game_state: GameState):
        """Draw HUD during ship placement."""
        # Current player
        player = game_state.player1
        if game_state.setup_phase.name == "PLACING_SHIPS_P2":
            player = game_state.player2

        if player:
            text = f"{player.name} - Place your ships"
            status = self._font_manager.render_text(
                text, FONT_SIZE_LARGE, COLOR_TEXT, bold=True
            )
            if status:
                x = (WINDOW_WIDTH - status.get_width()) // 2
                surface.blit(status, (x, STATUS_BAR_Y + 10))

        # Instructions
        instructions = "Left-click to place | R or Right-click to rotate | Auto-place: A"
        inst_surface = self._font_manager.render_text(
            instructions, FONT_SIZE_SMALL, (150, 180, 200)
        )
        if inst_surface:
            x = (WINDOW_WIDTH - inst_surface.get_width()) // 2
            surface.blit(inst_surface, (x, STATUS_BAR_Y + 45))

    def _draw_playing_hud(self, surface: pygame.Surface, game_state: GameState):
        """Draw HUD during gameplay."""
        current = game_state.current_player
        opponent = game_state.opponent

        if not current or not opponent:
            return

        # Turn indicator (centered)
        turn_text = f"Turn {game_state.turn_count}: {current.name}'s turn"
        turn_surface = self._font_manager.render_text(
            turn_text, FONT_SIZE_LARGE, COLOR_TEXT, bold=True
        )
        if turn_surface:
            x = (WINDOW_WIDTH - turn_surface.get_width()) // 2
            surface.blit(turn_surface, (x, STATUS_BAR_Y + 8))

        # Player 1 ships (left side)
        self._draw_ships_remaining(surface, game_state.player1, 30, STATUS_BAR_Y + 35)

        # Player 2 ships (right side)
        self._draw_ships_remaining(surface, game_state.player2,
                                   WINDOW_WIDTH - 200, STATUS_BAR_Y + 35)

        # Last action message
        if game_state.last_action_message:
            msg = self._font_manager.render_text(
                game_state.last_action_message, FONT_SIZE_MEDIUM, (200, 220, 255)
            )
            if msg:
                x = (WINDOW_WIDTH - msg.get_width()) // 2
                surface.blit(msg, (x, STATUS_BAR_Y + 50))

    def _draw_ships_remaining(self, surface: pygame.Surface, player: Player,
                               x: int, y: int):
        """Draw ship status icons for a player.

        Args:
            surface: Surface to draw on
            player: Player to show ships for
            x: X position
            y: Y position
        """
        if not player:
            return

        # Player name
        name_surface = self._font_manager.render_text(
            player.name, FONT_SIZE_SMALL, COLOR_TEXT
        )
        if name_surface:
            surface.blit(name_surface, (x, y))

        # Ship indicators
        ship_y = y + 2
        ship_x = x + 80

        ships = player.board.ships
        ship_status = {}
        for ship in ships:
            ship_status[ship.ship_type] = ship.is_sunk()

        for ship_type in ShipType:
            is_sunk = ship_status.get(ship_type, False)
            color = COLOR_SUNK if is_sunk else COLOR_SHIP

            # Draw small ship icon (rectangles representing size)
            for i in range(ship_type.size):
                rect = pygame.Rect(ship_x + i * 8, ship_y, 6, 10)
                pygame.draw.rect(surface, color, rect)

            ship_x += ship_type.size * 8 + 10

    def _draw_game_over_hud(self, surface: pygame.Surface, game_state: GameState):
        """Draw HUD when game is over."""
        winner = game_state.winner

        if winner:
            text = f"GAME OVER - {winner.name} wins!"
            color = (100, 255, 100)
        else:
            text = "GAME OVER"
            color = COLOR_TEXT

        game_over = self._font_manager.render_text(
            text, FONT_SIZE_LARGE, color, bold=True
        )
        if game_over:
            x = (WINDOW_WIDTH - game_over.get_width()) // 2
            surface.blit(game_over, (x, STATUS_BAR_Y + 10))

        # Instructions
        instructions = "Press ENTER for new game | ESC for menu"
        inst_surface = self._font_manager.render_text(
            instructions, FONT_SIZE_SMALL, (150, 180, 200)
        )
        if inst_surface:
            x = (WINDOW_WIDTH - inst_surface.get_width()) // 2
            surface.blit(inst_surface, (x, STATUS_BAR_Y + 45))

    def _draw_message(self, surface: pygame.Surface):
        """Draw the temporary message."""
        # Calculate alpha for fade effect
        if self._message_timer < 0.5:
            alpha = int(255 * (self._message_timer / 0.5))
        else:
            alpha = 255

        # Draw message background
        msg_surface = self._font_manager.render_text(
            self._message, FONT_SIZE_LARGE, COLOR_TEXT, bold=True
        )
        if msg_surface:
            # Create a surface with alpha
            bg_width = msg_surface.get_width() + 40
            bg_height = msg_surface.get_height() + 20
            bg = pygame.Surface((bg_width, bg_height))
            bg.fill((0, 0, 0))
            bg.set_alpha(min(180, alpha))

            x = (WINDOW_WIDTH - bg_width) // 2
            y = 300

            surface.blit(bg, (x, y))

            # Draw text
            msg_surface.set_alpha(alpha)
            surface.blit(msg_surface, (x + 20, y + 10))

    def draw_ship_to_place(self, surface: pygame.Surface, ship_type: ShipType,
                           orientation: str, x: int, y: int):
        """Draw the current ship being placed.

        Args:
            surface: Surface to draw on
            ship_type: Type of ship being placed
            orientation: 'horizontal' or 'vertical'
            x: X position
            y: Y position
        """
        text = f"Placing: {ship_type.display_name} ({ship_type.size} cells)"
        ship_surface = self._font_manager.render_text(
            text, FONT_SIZE_MEDIUM, COLOR_TEXT
        )
        if ship_surface:
            surface.blit(ship_surface, (x, y))

        # Draw orientation indicator
        orient_text = f"Orientation: {orientation}"
        orient_surface = self._font_manager.render_text(
            orient_text, FONT_SIZE_SMALL, (150, 180, 200)
        )
        if orient_surface:
            surface.blit(orient_surface, (x, y + 25))
