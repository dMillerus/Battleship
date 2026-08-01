"""Cell class for Battleship grid."""

from enum import Enum
from typing import Optional

from .coordinate import Coordinate


class CellState(Enum):
    """Possible states of a cell on the grid."""
    EMPTY = "empty"          # Water, not attacked
    SHIP = "ship"            # Has ship, not attacked
    HIT = "hit"              # Has ship, was attacked
    MISS = "miss"            # No ship, was attacked


class Cell:
    """Represents a single cell on the Battleship grid."""

    def __init__(self, coordinate: Coordinate):
        """Initialize a cell.

        Args:
            coordinate: The coordinate of this cell
        """
        self._coordinate = coordinate
        self._state = CellState.EMPTY
        self._ship_id: Optional[int] = None  # Reference to ship occupying this cell

    @property
    def coordinate(self) -> Coordinate:
        """Get the cell's coordinate."""
        return self._coordinate

    @property
    def state(self) -> CellState:
        """Get the current state of the cell."""
        return self._state

    @property
    def ship_id(self) -> Optional[int]:
        """Get the ID of the ship occupying this cell, if any."""
        return self._ship_id

    @property
    def has_ship(self) -> bool:
        """Check if this cell contains a ship."""
        return self._state in (CellState.SHIP, CellState.HIT)

    @property
    def is_attacked(self) -> bool:
        """Check if this cell has been attacked."""
        return self._state in (CellState.HIT, CellState.MISS)

    @property
    def is_hit(self) -> bool:
        """Check if this cell was a hit."""
        return self._state == CellState.HIT

    @property
    def is_miss(self) -> bool:
        """Check if this cell was a miss."""
        return self._state == CellState.MISS

    def place_ship(self, ship_id: int) -> bool:
        """Place a ship on this cell.

        Args:
            ship_id: ID of the ship to place

        Returns:
            True if ship was placed, False if cell already occupied
        """
        if self._state != CellState.EMPTY:
            return False
        self._state = CellState.SHIP
        self._ship_id = ship_id
        return True

    def remove_ship(self) -> bool:
        """Remove ship from this cell.

        Returns:
            True if ship was removed, False if no ship or already attacked
        """
        if self._state == CellState.SHIP:
            self._state = CellState.EMPTY
            self._ship_id = None
            return True
        return False

    def attack(self) -> CellState:
        """Attack this cell.

        Returns:
            New state after attack (HIT or MISS)
        """
        if self._state == CellState.SHIP:
            self._state = CellState.HIT
        elif self._state == CellState.EMPTY:
            self._state = CellState.MISS
        # If already attacked, state doesn't change
        return self._state

    def reset(self):
        """Reset cell to empty state."""
        self._state = CellState.EMPTY
        self._ship_id = None

    def __repr__(self) -> str:
        return f"Cell({self._coordinate}, {self._state.value})"

    def __str__(self) -> str:
        symbols = {
            CellState.EMPTY: '~',
            CellState.SHIP: '#',
            CellState.HIT: 'X',
            CellState.MISS: 'O'
        }
        return symbols[self._state]
