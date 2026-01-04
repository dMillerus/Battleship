"""Ship placement validation for Battleship."""

from typing import Tuple, List, Optional
from ..models.board import GameBoard
from ..models.ship import Ship, ShipType, Orientation
from ..models.coordinate import Coordinate
from ..utils.constants import GRID_SIZE, SHIPS


class PlacementValidator:
    """Validates ship placement according to Battleship rules."""

    @staticmethod
    def validate_placement(board: GameBoard, ship_type: ShipType,
                          start: Coordinate, orientation: Orientation) -> Tuple[bool, str]:
        """Validate a ship placement.

        Args:
            board: The game board
            ship_type: Type of ship to place
            start: Starting coordinate
            orientation: Ship orientation

        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check if start coordinate is valid
        if not start.is_valid():
            return False, "Starting position is out of bounds"

        # Calculate end position
        size = ship_type.size
        if orientation == Orientation.HORIZONTAL:
            end_col = start.col + size - 1
            end_row = start.row
        else:
            end_col = start.col
            end_row = start.row + size - 1

        # Check if ship fits within grid
        if end_col >= GRID_SIZE:
            return False, "Ship extends beyond the right edge of the grid"
        if end_row >= GRID_SIZE:
            return False, "Ship extends beyond the bottom edge of the grid"

        # Check for overlap with existing ships
        return board.can_place_ship(ship_type, start, orientation)

    @staticmethod
    def get_placement_coordinates(ship_type: ShipType, start: Coordinate,
                                  orientation: Orientation) -> List[Coordinate]:
        """Get all coordinates a ship would occupy.

        Args:
            ship_type: Type of ship
            start: Starting coordinate
            orientation: Ship orientation

        Returns:
            List of coordinates the ship would occupy
        """
        coords = []
        for i in range(ship_type.size):
            if orientation == Orientation.HORIZONTAL:
                coords.append(Coordinate(start.col + i, start.row))
            else:
                coords.append(Coordinate(start.col, start.row + i))
        return coords

    @staticmethod
    def is_placement_complete(board: GameBoard) -> bool:
        """Check if all ships have been placed.

        Args:
            board: The game board to check

        Returns:
            True if all 5 ships are placed
        """
        return board.total_ships == len(SHIPS)

    @staticmethod
    def get_remaining_ships(board: GameBoard) -> List[ShipType]:
        """Get list of ship types not yet placed.

        Args:
            board: The game board

        Returns:
            List of ShipType that still need to be placed
        """
        placed_types = [ship.ship_type for ship in board.ships]
        all_types = list(ShipType)
        return [st for st in all_types if st not in placed_types]

    @staticmethod
    def auto_place_ships(board: GameBoard) -> bool:
        """Automatically place all ships randomly on the board.

        Args:
            board: The game board

        Returns:
            True if all ships were successfully placed
        """
        import random

        remaining = PlacementValidator.get_remaining_ships(board)

        for ship_type in remaining:
            placed = False
            attempts = 0
            max_attempts = 100

            while not placed and attempts < max_attempts:
                col = random.randint(0, GRID_SIZE - 1)
                row = random.randint(0, GRID_SIZE - 1)
                orientation = random.choice([Orientation.HORIZONTAL, Orientation.VERTICAL])
                start = Coordinate(col, row)

                is_valid, _ = PlacementValidator.validate_placement(
                    board, ship_type, start, orientation
                )

                if is_valid:
                    ship, _ = board.place_ship(ship_type, start, orientation)
                    if ship:
                        placed = True

                attempts += 1

            if not placed:
                return False

        return True
