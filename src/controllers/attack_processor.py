"""Attack processing for Battleship."""

from enum import Enum
from typing import NamedTuple, Optional

from ..models.board import GameBoard
from ..models.cell import CellState
from ..models.coordinate import Coordinate
from ..models.ship import Ship


class AttackResult(Enum):
    """Possible results of an attack."""
    HIT = "hit"
    MISS = "miss"
    SUNK = "sunk"
    INVALID = "invalid"
    ALREADY_ATTACKED = "already_attacked"


class AttackOutcome(NamedTuple):
    """Detailed outcome of an attack."""
    result: AttackResult
    coordinate: Coordinate
    ship: Optional[Ship]
    message: str
    is_game_over: bool


class AttackProcessor:
    """Processes attacks and determines outcomes."""

    @staticmethod
    def process_attack(board: GameBoard, coord: Coordinate) -> AttackOutcome:
        """Process an attack on a coordinate.

        Args:
            board: The target board
            coord: Coordinate to attack

        Returns:
            AttackOutcome with full details of the attack result
        """
        # Validate attack
        is_valid, error = board.is_valid_attack(coord)
        if not is_valid:
            if "already" in error.lower():
                return AttackOutcome(
                    result=AttackResult.ALREADY_ATTACKED,
                    coordinate=coord,
                    ship=None,
                    message=f"{coord}: Already attacked!",
                    is_game_over=False
                )
            return AttackOutcome(
                result=AttackResult.INVALID,
                coordinate=coord,
                ship=None,
                message=f"Invalid attack: {error}",
                is_game_over=False
            )

        # Process the attack
        cell_state, ship = board.receive_attack(coord)

        # Determine result
        if cell_state == CellState.HIT:
            if ship and ship.is_sunk():
                # Check for game over
                is_game_over = board.all_ships_sunk
                return AttackOutcome(
                    result=AttackResult.SUNK,
                    coordinate=coord,
                    ship=ship,
                    message=f"{coord}: {ship.name} SUNK!",
                    is_game_over=is_game_over
                )
            else:
                return AttackOutcome(
                    result=AttackResult.HIT,
                    coordinate=coord,
                    ship=ship,
                    message=f"{coord}: HIT!",
                    is_game_over=False
                )
        else:
            return AttackOutcome(
                result=AttackResult.MISS,
                coordinate=coord,
                ship=None,
                message=f"{coord}: MISS",
                is_game_over=False
            )

    @staticmethod
    def is_valid_attack(board: GameBoard, coord: Coordinate) -> bool:
        """Check if an attack is valid without processing it.

        Args:
            board: Target board
            coord: Coordinate to check

        Returns:
            True if the attack would be valid
        """
        is_valid, _ = board.is_valid_attack(coord)
        return is_valid

    @staticmethod
    def get_attack_stats(board: GameBoard) -> dict:
        """Get attack statistics for a board.

        Args:
            board: The board to analyze

        Returns:
            Dictionary with attack statistics
        """
        attacked = board.get_attacked_coordinates()
        hits = board.get_hit_coordinates()

        total_cells = 100
        attacked_count = len(attacked)
        hit_count = len(hits)
        miss_count = attacked_count - hit_count

        return {
            'total_attacks': attacked_count,
            'hits': hit_count,
            'misses': miss_count,
            'accuracy': hit_count / attacked_count if attacked_count > 0 else 0,
            'cells_remaining': total_cells - attacked_count,
            'ships_sunk': sum(1 for ship in board.ships if ship.is_sunk()),
            'ships_remaining': board.ships_remaining
        }
