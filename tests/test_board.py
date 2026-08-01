"""Tests for GameBoard class."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.models.board import GameBoard
from src.models.cell import CellState
from src.models.coordinate import Coordinate
from src.models.ship import Orientation, ShipType


class TestGameBoard(unittest.TestCase):
    """Test cases for GameBoard class."""

    def setUp(self):
        """Set up test fixtures."""
        self.board = GameBoard()

    def test_empty_board(self):
        """Test initial empty board state."""
        self.assertEqual(self.board.total_ships, 0)
        self.assertEqual(self.board.ships_remaining, 0)
        self.assertFalse(self.board.all_ships_sunk)

    def test_get_cell(self):
        """Test getting cells from board."""
        # Valid cells
        cell = self.board.get_cell(Coordinate(0, 0))
        self.assertIsNotNone(cell)
        self.assertEqual(cell.state, CellState.EMPTY)

        cell = self.board.get_cell(Coordinate(9, 9))
        self.assertIsNotNone(cell)

        # Invalid cells
        cell = self.board.get_cell(Coordinate(-1, 0))
        self.assertIsNone(cell)

        cell = self.board.get_cell(Coordinate(10, 0))
        self.assertIsNone(cell)

    def test_place_ship_valid(self):
        """Test valid ship placement."""
        ship, error = self.board.place_ship(
            ShipType.DESTROYER,
            Coordinate(0, 0),
            Orientation.HORIZONTAL
        )

        self.assertIsNotNone(ship)
        self.assertEqual(error, "")
        self.assertEqual(self.board.total_ships, 1)

        # Check cells are marked
        self.assertEqual(self.board.get_cell_state(Coordinate(0, 0)), CellState.SHIP)
        self.assertEqual(self.board.get_cell_state(Coordinate(1, 0)), CellState.SHIP)
        self.assertEqual(self.board.get_cell_state(Coordinate(2, 0)), CellState.EMPTY)

    def test_place_ship_out_of_bounds(self):
        """Test ship placement out of bounds."""
        ship, error = self.board.place_ship(
            ShipType.CARRIER,
            Coordinate(8, 0),
            Orientation.HORIZONTAL
        )

        self.assertIsNone(ship)
        self.assertIn("out of bounds", error.lower())

    def test_place_ship_overlap(self):
        """Test ship placement with overlap."""
        # Place first ship
        self.board.place_ship(
            ShipType.BATTLESHIP,
            Coordinate(2, 2),
            Orientation.HORIZONTAL
        )

        # Try to place overlapping ship
        ship, error = self.board.place_ship(
            ShipType.CRUISER,
            Coordinate(3, 1),
            Orientation.VERTICAL
        )

        self.assertIsNone(ship)
        self.assertIn("overlap", error.lower())

    def test_can_place_ship(self):
        """Test placement validation."""
        # Valid placement
        can_place, _ = self.board.can_place_ship(
            ShipType.SUBMARINE,
            Coordinate(5, 5),
            Orientation.VERTICAL
        )
        self.assertTrue(can_place)

        # Invalid - out of bounds
        can_place, error = self.board.can_place_ship(
            ShipType.CARRIER,
            Coordinate(7, 0),
            Orientation.HORIZONTAL
        )
        self.assertFalse(can_place)

    def test_receive_attack_miss(self):
        """Test attack on empty cell."""
        result, ship = self.board.receive_attack(Coordinate(5, 5))

        self.assertEqual(result, CellState.MISS)
        self.assertIsNone(ship)
        self.assertEqual(self.board.get_cell_state(Coordinate(5, 5)), CellState.MISS)

    def test_receive_attack_hit(self):
        """Test attack on ship."""
        self.board.place_ship(
            ShipType.DESTROYER,
            Coordinate(3, 3),
            Orientation.HORIZONTAL
        )

        result, ship = self.board.receive_attack(Coordinate(3, 3))

        self.assertEqual(result, CellState.HIT)
        self.assertIsNotNone(ship)
        self.assertEqual(ship.name, "Destroyer")
        self.assertEqual(self.board.get_cell_state(Coordinate(3, 3)), CellState.HIT)

    def test_receive_attack_sinks_ship(self):
        """Test attack that sinks a ship."""
        self.board.place_ship(
            ShipType.DESTROYER,
            Coordinate(0, 0),
            Orientation.HORIZONTAL
        )

        # First hit
        result, ship = self.board.receive_attack(Coordinate(0, 0))
        self.assertEqual(result, CellState.HIT)
        self.assertFalse(ship.is_sunk())

        # Second hit sinks it
        result, ship = self.board.receive_attack(Coordinate(1, 0))
        self.assertEqual(result, CellState.HIT)
        self.assertTrue(ship.is_sunk())

    def test_is_valid_attack(self):
        """Test attack validation."""
        # Valid attack
        is_valid, _ = self.board.is_valid_attack(Coordinate(5, 5))
        self.assertTrue(is_valid)

        # Attack same cell twice
        self.board.receive_attack(Coordinate(5, 5))
        is_valid, error = self.board.is_valid_attack(Coordinate(5, 5))
        self.assertFalse(is_valid)
        self.assertIn("already", error.lower())

        # Out of bounds
        is_valid, _ = self.board.is_valid_attack(Coordinate(10, 10))
        self.assertFalse(is_valid)

    def test_all_ships_sunk(self):
        """Test game over detection."""
        # Place one small ship
        self.board.place_ship(
            ShipType.DESTROYER,
            Coordinate(0, 0),
            Orientation.HORIZONTAL
        )

        self.assertFalse(self.board.all_ships_sunk)

        # Sink it
        self.board.receive_attack(Coordinate(0, 0))
        self.assertFalse(self.board.all_ships_sunk)

        self.board.receive_attack(Coordinate(1, 0))
        self.assertTrue(self.board.all_ships_sunk)

    def test_get_unattacked_coordinates(self):
        """Test getting list of unattacked coordinates."""
        unattacked = self.board.get_unattacked_coordinates()
        self.assertEqual(len(unattacked), 100)  # 10x10 grid

        # Attack one cell
        self.board.receive_attack(Coordinate(0, 0))
        unattacked = self.board.get_unattacked_coordinates()
        self.assertEqual(len(unattacked), 99)

    def test_reset(self):
        """Test board reset."""
        # Setup some state
        self.board.place_ship(
            ShipType.CARRIER,
            Coordinate(0, 0),
            Orientation.HORIZONTAL
        )
        self.board.receive_attack(Coordinate(0, 0))

        # Reset
        self.board.reset()

        self.assertEqual(self.board.total_ships, 0)
        self.assertEqual(self.board.get_cell_state(Coordinate(0, 0)), CellState.EMPTY)


if __name__ == '__main__':
    unittest.main()
