"""Coordinate class for Battleship grid positions."""

from typing import Tuple, Optional
import re
from ..utils.constants import GRID_SIZE, COLUMN_LABELS


class Coordinate:
    """Represents a position on the Battleship grid.

    Supports both string notation (A1-J10) and tuple notation (0-9, 0-9).
    """

    def __init__(self, col: int, row: int):
        """Initialize a coordinate.

        Args:
            col: Column index (0-9)
            row: Row index (0-9)
        """
        self._col = col
        self._row = row

    @property
    def col(self) -> int:
        """Get column index (0-9)."""
        return self._col

    @property
    def row(self) -> int:
        """Get row index (0-9)."""
        return self._row

    @property
    def x(self) -> int:
        """Alias for column (for pixel calculations)."""
        return self._col

    @property
    def y(self) -> int:
        """Alias for row (for pixel calculations)."""
        return self._row

    def is_valid(self) -> bool:
        """Check if coordinate is within grid bounds."""
        return 0 <= self._col < GRID_SIZE and 0 <= self._row < GRID_SIZE

    @classmethod
    def from_string(cls, coord_str: str) -> Optional['Coordinate']:
        """Parse a coordinate from string notation (e.g., 'A1', 'J10').

        Args:
            coord_str: String in format [A-J][1-10]

        Returns:
            Coordinate object or None if invalid format
        """
        if not coord_str or not isinstance(coord_str, str):
            return None

        coord_str = coord_str.upper().strip()

        # Match pattern: letter followed by 1 or 2 digits
        match = re.match(r'^([A-J])(\d{1,2})$', coord_str)
        if not match:
            return None

        col_letter, row_str = match.groups()
        col = COLUMN_LABELS.index(col_letter)
        row = int(row_str) - 1  # Convert to 0-indexed

        coord = cls(col, row)
        return coord if coord.is_valid() else None

    @classmethod
    def from_tuple(cls, pos: Tuple[int, int]) -> 'Coordinate':
        """Create coordinate from tuple (col, row)."""
        return cls(pos[0], pos[1])

    def to_string(self) -> str:
        """Convert to string notation (e.g., 'A1')."""
        if not self.is_valid():
            return f"({self._col},{self._row})"
        return f"{COLUMN_LABELS[self._col]}{self._row + 1}"

    def to_tuple(self) -> Tuple[int, int]:
        """Convert to tuple (col, row)."""
        return (self._col, self._row)

    def offset(self, dcol: int, drow: int) -> 'Coordinate':
        """Return a new coordinate offset by the given amounts."""
        return Coordinate(self._col + dcol, self._row + drow)

    def adjacent(self) -> list:
        """Return list of adjacent coordinates (up, down, left, right)."""
        offsets = [(0, -1), (0, 1), (-1, 0), (1, 0)]
        return [
            self.offset(dc, dr)
            for dc, dr in offsets
            if self.offset(dc, dr).is_valid()
        ]

    def __eq__(self, other) -> bool:
        if not isinstance(other, Coordinate):
            return False
        return self._col == other._col and self._row == other._row

    def __hash__(self) -> int:
        return hash((self._col, self._row))

    def __repr__(self) -> str:
        return f"Coordinate({self.to_string()})"

    def __str__(self) -> str:
        return self.to_string()
