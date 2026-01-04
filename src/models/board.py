"""GameBoard class for Battleship."""

from typing import List, Optional, Tuple, Dict
from .coordinate import Coordinate
from .cell import Cell, CellState
from .ship import Ship, ShipType, Orientation
from ..utils.constants import GRID_SIZE


class GameBoard:
    """Represents a 10x10 Battleship game board."""

    def __init__(self):
        """Initialize an empty game board."""
        self._grid: List[List[Cell]] = [
            [Cell(Coordinate(col, row)) for col in range(GRID_SIZE)]
            for row in range(GRID_SIZE)
        ]
        self._ships: Dict[int, Ship] = {}
        self._next_ship_id = 0

    @property
    def ships(self) -> List[Ship]:
        """Get list of all ships on the board."""
        return list(self._ships.values())

    @property
    def ships_remaining(self) -> int:
        """Get count of ships not yet sunk."""
        return sum(1 for ship in self._ships.values() if not ship.is_sunk())

    @property
    def all_ships_sunk(self) -> bool:
        """Check if all ships have been sunk."""
        return len(self._ships) > 0 and all(ship.is_sunk() for ship in self._ships.values())

    @property
    def total_ships(self) -> int:
        """Get total number of ships placed."""
        return len(self._ships)

    def get_cell(self, coord: Coordinate) -> Optional[Cell]:
        """Get cell at the given coordinate.

        Args:
            coord: Coordinate to look up

        Returns:
            Cell at that position, or None if out of bounds
        """
        if not coord.is_valid():
            return None
        return self._grid[coord.row][coord.col]

    def get_cell_state(self, coord: Coordinate) -> Optional[CellState]:
        """Get the state of a cell at the given coordinate."""
        cell = self.get_cell(coord)
        return cell.state if cell else None

    def get_ship_at(self, coord: Coordinate) -> Optional[Ship]:
        """Get the ship at the given coordinate, if any."""
        cell = self.get_cell(coord)
        if cell and cell.ship_id is not None:
            return self._ships.get(cell.ship_id)
        return None

    def can_place_ship(self, ship_type: ShipType, start: Coordinate,
                       orientation: Orientation) -> Tuple[bool, str]:
        """Check if a ship can be placed at the given position.

        Args:
            ship_type: Type of ship to place
            start: Starting coordinate
            orientation: Ship orientation

        Returns:
            Tuple of (can_place, error_message)
        """
        # Create temporary ship to check coordinates
        temp_ship = Ship(ship_type, start, orientation)

        # Check bounds
        if not temp_ship.is_within_bounds():
            return False, "Ship would be out of bounds"

        # Check for overlap with existing ships
        for coord in temp_ship.coordinates:
            cell = self.get_cell(coord)
            if cell and cell.has_ship:
                return False, "Ship would overlap with another ship"

        return True, ""

    def place_ship(self, ship_type: ShipType, start: Coordinate,
                   orientation: Orientation) -> Tuple[Optional[Ship], str]:
        """Place a ship on the board.

        Args:
            ship_type: Type of ship to place
            start: Starting coordinate
            orientation: Ship orientation

        Returns:
            Tuple of (placed_ship, error_message)
        """
        can_place, error = self.can_place_ship(ship_type, start, orientation)
        if not can_place:
            return None, error

        # Create and register ship
        ship = Ship(ship_type, start, orientation)
        ship_id = self._next_ship_id
        self._next_ship_id += 1
        self._ships[ship_id] = ship

        # Mark cells as occupied
        for coord in ship.coordinates:
            cell = self.get_cell(coord)
            if cell:
                cell.place_ship(ship_id)

        return ship, ""

    def remove_ship(self, ship: Ship) -> bool:
        """Remove a ship from the board.

        Args:
            ship: Ship to remove

        Returns:
            True if ship was removed
        """
        # Find ship ID
        ship_id = None
        for sid, s in self._ships.items():
            if s is ship:
                ship_id = sid
                break

        if ship_id is None:
            return False

        # Clear cells
        for coord in ship.coordinates:
            cell = self.get_cell(coord)
            if cell:
                cell.remove_ship()

        # Remove from registry
        del self._ships[ship_id]
        return True

    def receive_attack(self, coord: Coordinate) -> Tuple[CellState, Optional[Ship]]:
        """Process an attack on this board.

        Args:
            coord: Coordinate to attack

        Returns:
            Tuple of (result_state, ship_if_hit)
        """
        cell = self.get_cell(coord)
        if not cell:
            return CellState.MISS, None

        # Get ship before attack (if any)
        ship = self.get_ship_at(coord)

        # Process attack
        result = cell.attack()

        # Register hit on ship if applicable
        if result == CellState.HIT and ship:
            ship.register_hit(coord)

        return result, ship

    def is_valid_attack(self, coord: Coordinate) -> Tuple[bool, str]:
        """Check if an attack on this coordinate is valid.

        Args:
            coord: Coordinate to check

        Returns:
            Tuple of (is_valid, error_message)
        """
        if not coord.is_valid():
            return False, "Coordinate out of bounds"

        cell = self.get_cell(coord)
        if cell and cell.is_attacked:
            return False, "Cell already attacked"

        return True, ""

    def get_attacked_coordinates(self) -> List[Coordinate]:
        """Get list of all attacked coordinates."""
        attacked = []
        for row in self._grid:
            for cell in row:
                if cell.is_attacked:
                    attacked.append(cell.coordinate)
        return attacked

    def get_unattacked_coordinates(self) -> List[Coordinate]:
        """Get list of all unattacked coordinates."""
        unattacked = []
        for row in self._grid:
            for cell in row:
                if not cell.is_attacked:
                    unattacked.append(cell.coordinate)
        return unattacked

    def get_hit_coordinates(self) -> List[Coordinate]:
        """Get list of all hit coordinates."""
        hits = []
        for row in self._grid:
            for cell in row:
                if cell.is_hit:
                    hits.append(cell.coordinate)
        return hits

    def reset(self):
        """Reset the board to empty state."""
        for row in self._grid:
            for cell in row:
                cell.reset()
        self._ships.clear()
        self._next_ship_id = 0

    def to_string(self, hide_ships: bool = False) -> str:
        """Convert board to string representation.

        Args:
            hide_ships: If True, don't show ship positions (for opponent view)

        Returns:
            String representation of the board
        """
        lines = ["  A B C D E F G H I J"]
        for row_idx, row in enumerate(self._grid):
            row_str = f"{row_idx + 1:2}"
            for cell in row:
                if hide_ships and cell.state == CellState.SHIP:
                    row_str += " ~"
                else:
                    row_str += f" {cell}"
            lines.append(row_str)
        return "\n".join(lines)

    def __repr__(self) -> str:
        return f"GameBoard(ships={len(self._ships)}, remaining={self.ships_remaining})"
