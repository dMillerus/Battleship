"""Ship class for Battleship game."""

from enum import Enum
from typing import List, Set, Optional
from .coordinate import Coordinate


class ShipType(Enum):
    """Enumeration of ship types with their sizes."""
    CARRIER = ("Carrier", 5)
    BATTLESHIP = ("Battleship", 4)
    CRUISER = ("Cruiser", 3)
    SUBMARINE = ("Submarine", 3)
    DESTROYER = ("Destroyer", 2)

    def __init__(self, display_name: str, size: int):
        self.display_name = display_name
        self.size = size


class Orientation(Enum):
    """Ship orientation on the grid."""
    HORIZONTAL = "horizontal"
    VERTICAL = "vertical"


class Ship:
    """Represents a ship on the Battleship grid."""

    def __init__(self, ship_type: ShipType, start: Coordinate, orientation: Orientation):
        """Initialize a ship.

        Args:
            ship_type: Type of ship (determines size)
            start: Starting coordinate (top-left corner)
            orientation: Horizontal or vertical placement
        """
        self._ship_type = ship_type
        self._start = start
        self._orientation = orientation
        self._hits: Set[Coordinate] = set()
        self._coordinates = self._calculate_coordinates()

    @property
    def ship_type(self) -> ShipType:
        """Get the ship type."""
        return self._ship_type

    @property
    def name(self) -> str:
        """Get the display name of the ship."""
        return self._ship_type.display_name

    @property
    def size(self) -> int:
        """Get the size of the ship."""
        return self._ship_type.size

    @property
    def start(self) -> Coordinate:
        """Get the starting coordinate."""
        return self._start

    @property
    def orientation(self) -> Orientation:
        """Get the orientation."""
        return self._orientation

    @property
    def coordinates(self) -> List[Coordinate]:
        """Get all coordinates occupied by this ship."""
        return self._coordinates.copy()

    @property
    def hits(self) -> Set[Coordinate]:
        """Get the set of hit coordinates."""
        return self._hits.copy()

    @property
    def hit_count(self) -> int:
        """Get number of hits on this ship."""
        return len(self._hits)

    def _calculate_coordinates(self) -> List[Coordinate]:
        """Calculate all coordinates occupied by this ship."""
        coords = []
        for i in range(self.size):
            if self._orientation == Orientation.HORIZONTAL:
                coords.append(self._start.offset(i, 0))
            else:
                coords.append(self._start.offset(0, i))
        return coords

    def occupies(self, coord: Coordinate) -> bool:
        """Check if this ship occupies the given coordinate."""
        return coord in self._coordinates

    def overlaps(self, other: 'Ship') -> bool:
        """Check if this ship overlaps with another ship."""
        other_coords = set(other.coordinates)
        return any(c in other_coords for c in self._coordinates)

    def is_within_bounds(self) -> bool:
        """Check if all coordinates are within the grid."""
        return all(c.is_valid() for c in self._coordinates)

    def register_hit(self, coord: Coordinate) -> bool:
        """Register a hit at the given coordinate.

        Args:
            coord: Coordinate that was hit

        Returns:
            True if this was a new hit on this ship, False otherwise
        """
        if coord in self._coordinates and coord not in self._hits:
            self._hits.add(coord)
            return True
        return False

    def is_hit_at(self, coord: Coordinate) -> bool:
        """Check if the ship has been hit at the given coordinate."""
        return coord in self._hits

    def is_sunk(self) -> bool:
        """Check if the ship has been sunk (all positions hit)."""
        return len(self._hits) >= self.size

    def damage_percentage(self) -> float:
        """Get the damage percentage (0.0 to 1.0)."""
        return len(self._hits) / self.size

    def __repr__(self) -> str:
        status = "SUNK" if self.is_sunk() else f"{self.hit_count}/{self.size} hits"
        return f"Ship({self.name}, {self._start}, {self._orientation.value}, {status})"

    def __str__(self) -> str:
        return f"{self.name} at {self._start}"


def create_ship(ship_type: ShipType, col: int, row: int,
                horizontal: bool = True) -> Ship:
    """Factory function to create a ship.

    Args:
        ship_type: Type of ship
        col: Starting column (0-9)
        row: Starting row (0-9)
        horizontal: True for horizontal, False for vertical

    Returns:
        New Ship instance
    """
    start = Coordinate(col, row)
    orientation = Orientation.HORIZONTAL if horizontal else Orientation.VERTICAL
    return Ship(ship_type, start, orientation)
