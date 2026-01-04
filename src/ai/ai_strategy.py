"""Base AI strategy interface for Battleship."""

from abc import ABC, abstractmethod
from typing import Optional, List, Set
from ..models.coordinate import Coordinate
from ..models.board import GameBoard


class AIStrategy(ABC):
    """Abstract base class for AI strategies."""

    def __init__(self):
        """Initialize the AI strategy."""
        self._attacked_coords: Set[Coordinate] = set()
        self._hit_coords: Set[Coordinate] = set()
        self._last_attack: Optional[Coordinate] = None

    @abstractmethod
    def get_next_attack(self, opponent_board: GameBoard) -> Coordinate:
        """Determine the next coordinate to attack.

        Args:
            opponent_board: The opponent's board (with visible attack results)

        Returns:
            Coordinate to attack next
        """
        pass

    def record_attack_result(self, coord: Coordinate, was_hit: bool, was_sunk: bool = False):
        """Record the result of an attack.

        Args:
            coord: Coordinate that was attacked
            was_hit: True if the attack was a hit
            was_sunk: True if a ship was sunk
        """
        self._attacked_coords.add(coord)
        self._last_attack = coord
        if was_hit:
            self._hit_coords.add(coord)
        if was_sunk:
            # Remove sunk ship hits from tracking (they don't need follow-up)
            pass

    def get_valid_targets(self, board: GameBoard) -> List[Coordinate]:
        """Get list of valid attack targets.

        Args:
            board: The opponent's board

        Returns:
            List of unattacked coordinates
        """
        return board.get_unattacked_coordinates()

    def reset(self):
        """Reset AI state for a new game."""
        self._attacked_coords.clear()
        self._hit_coords.clear()
        self._last_attack = None

    @property
    def name(self) -> str:
        """Get the strategy name."""
        return self.__class__.__name__
