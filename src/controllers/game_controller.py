"""Main game controller for Battleship."""

from typing import Optional, Tuple, List
from ..models.game_state import GameState, GamePhase, SetupSubPhase
from ..models.player import Player, PlayerType
from ..models.ship import ShipType, Orientation
from ..models.coordinate import Coordinate
from .placement_validator import PlacementValidator
from .attack_processor import AttackProcessor, AttackOutcome, AttackResult
from .turn_manager import TurnManager


class GameController:
    """Main controller that orchestrates the Battleship game."""

    def __init__(self):
        """Initialize the game controller."""
        self._game_state = GameState()
        self._turn_manager = TurnManager(self._game_state)
        self._current_ship_index = 0  # Index into ship placement order
        self._ship_order = list(ShipType)  # Order to place ships
        self._current_orientation = Orientation.HORIZONTAL

    @property
    def game_state(self) -> GameState:
        """Get the current game state."""
        return self._game_state

    @property
    def turn_manager(self) -> TurnManager:
        """Get the turn manager."""
        return self._turn_manager

    @property
    def current_ship_to_place(self) -> Optional[ShipType]:
        """Get the current ship type being placed."""
        if self._current_ship_index < len(self._ship_order):
            return self._ship_order[self._current_ship_index]
        return None

    @property
    def current_orientation(self) -> Orientation:
        """Get current ship placement orientation."""
        return self._current_orientation

    def toggle_orientation(self):
        """Toggle between horizontal and vertical orientation."""
        if self._current_orientation == Orientation.HORIZONTAL:
            self._current_orientation = Orientation.VERTICAL
        else:
            self._current_orientation = Orientation.HORIZONTAL

    def new_game(self, player1_name: str, player2_name: str,
                 player2_type: PlayerType = PlayerType.HUMAN) -> None:
        """Start a new game.

        Args:
            player1_name: Name for player 1
            player2_name: Name for player 2
            player2_type: Type of player 2 (human or AI)
        """
        self._game_state.reset()
        self._current_ship_index = 0
        self._current_orientation = Orientation.HORIZONTAL

        player1 = Player(player1_name, PlayerType.HUMAN)
        player2 = Player(player2_name, player2_type)

        self._game_state.set_players(player1, player2)
        self._game_state.start_setup()

    def get_current_placing_player(self) -> Optional[Player]:
        """Get the player currently placing ships."""
        if self._game_state.phase != GamePhase.SETUP:
            return None
        if self._game_state.setup_phase == SetupSubPhase.PLACING_SHIPS_P1:
            return self._game_state.player1
        elif self._game_state.setup_phase == SetupSubPhase.PLACING_SHIPS_P2:
            return self._game_state.player2
        return None

    def validate_ship_placement(self, coord: Coordinate) -> Tuple[bool, str]:
        """Validate if current ship can be placed at coordinate.

        Args:
            coord: Starting coordinate for ship

        Returns:
            Tuple of (is_valid, error_message)
        """
        player = self.get_current_placing_player()
        ship_type = self.current_ship_to_place

        if not player or not ship_type:
            return False, "Not in ship placement phase"

        return PlacementValidator.validate_placement(
            player.board, ship_type, coord, self._current_orientation
        )

    def place_ship(self, coord: Coordinate) -> Tuple[bool, str]:
        """Place the current ship at the given coordinate.

        Args:
            coord: Starting coordinate for ship

        Returns:
            Tuple of (success, message)
        """
        player = self.get_current_placing_player()
        ship_type = self.current_ship_to_place

        if not player or not ship_type:
            return False, "Not in ship placement phase"

        # Validate placement
        is_valid, error = self.validate_ship_placement(coord)
        if not is_valid:
            return False, error

        # Place the ship
        ship, error = player.board.place_ship(
            ship_type, coord, self._current_orientation
        )

        if not ship:
            return False, error

        # Move to next ship
        self._current_ship_index += 1

        # Check if all ships placed
        if self._current_ship_index >= len(self._ship_order):
            self._finish_player_placement()

        return True, f"{ship_type.display_name} placed at {coord}"

    def _finish_player_placement(self):
        """Handle completion of ship placement for current player."""
        player = self.get_current_placing_player()
        if player:
            player.set_ready(True)

        # Reset for next player or start game
        self._current_ship_index = 0
        self._current_orientation = Orientation.HORIZONTAL

        if self._game_state.setup_phase == SetupSubPhase.PLACING_SHIPS_P1:
            self._game_state.advance_setup()
            # If player 2 is AI, auto-place their ships
            if self._game_state.player2 and self._game_state.player2.is_ai:
                self._auto_place_ai_ships()
        elif self._game_state.setup_phase == SetupSubPhase.PLACING_SHIPS_P2:
            self._game_state.advance_setup()
            self._game_state.start_game()

    def _auto_place_ai_ships(self):
        """Automatically place ships for AI player."""
        player = self._game_state.player2
        if player and player.is_ai:
            PlacementValidator.auto_place_ships(player.board)
            player.set_ready(True)
            self._game_state.advance_setup()
            self._game_state.start_game()

    def auto_place_current_player_ships(self) -> bool:
        """Auto-place ships for current placing player.

        Returns:
            True if successful
        """
        player = self.get_current_placing_player()
        if not player:
            return False

        # Clear existing ships
        player.board.reset()

        # Auto place
        success = PlacementValidator.auto_place_ships(player.board)
        if success:
            self._finish_player_placement()
        return success

    def process_attack(self, coord: Coordinate) -> Tuple[bool, AttackOutcome]:
        """Process an attack from the current player.

        Args:
            coord: Coordinate to attack

        Returns:
            Tuple of (success, attack_outcome)
        """
        return self._turn_manager.execute_turn(coord)

    def is_game_over(self) -> bool:
        """Check if the game is over."""
        return self._game_state.phase == GamePhase.GAME_OVER

    def get_winner(self) -> Optional[Player]:
        """Get the winning player, if any."""
        return self._game_state.winner

    def pause_game(self):
        """Pause the game."""
        self._game_state.pause()

    def resume_game(self):
        """Resume the game."""
        self._game_state.resume()

    def restart_game(self):
        """Restart the current game with same players."""
        p1 = self._game_state.player1
        p2 = self._game_state.player2

        if p1 and p2:
            self.new_game(
                p1.name,
                p2.name,
                p2.player_type
            )

    def return_to_menu(self):
        """Return to main menu."""
        self._game_state.return_to_menu()

    def get_placement_preview(self, coord: Coordinate) -> List[Coordinate]:
        """Get preview coordinates for ship placement.

        Args:
            coord: Starting coordinate

        Returns:
            List of coordinates the ship would occupy
        """
        ship_type = self.current_ship_to_place
        if not ship_type:
            return []

        return PlacementValidator.get_placement_coordinates(
            ship_type, coord, self._current_orientation
        )

    def get_ships_to_place(self) -> List[ShipType]:
        """Get list of ships still needing to be placed."""
        return self._ship_order[self._current_ship_index:]

    def get_placed_ships_count(self) -> int:
        """Get count of ships already placed by current player."""
        return self._current_ship_index
