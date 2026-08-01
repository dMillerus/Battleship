"""Tests for Ship class."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.models.coordinate import Coordinate
from src.models.ship import Orientation, Ship, ShipType, create_ship


class TestShip(unittest.TestCase):
    """Test cases for Ship class."""

    def test_create_horizontal_ship(self):
        """Test creating a horizontal ship."""
        ship = Ship(ShipType.DESTROYER, Coordinate(0, 0), Orientation.HORIZONTAL)

        self.assertEqual(ship.name, "Destroyer")
        self.assertEqual(ship.size, 2)
        self.assertEqual(len(ship.coordinates), 2)
        self.assertEqual(ship.coordinates[0], Coordinate(0, 0))
        self.assertEqual(ship.coordinates[1], Coordinate(1, 0))

    def test_create_vertical_ship(self):
        """Test creating a vertical ship."""
        ship = Ship(ShipType.CRUISER, Coordinate(2, 3), Orientation.VERTICAL)

        self.assertEqual(ship.name, "Cruiser")
        self.assertEqual(ship.size, 3)
        self.assertEqual(len(ship.coordinates), 3)
        self.assertEqual(ship.coordinates[0], Coordinate(2, 3))
        self.assertEqual(ship.coordinates[1], Coordinate(2, 4))
        self.assertEqual(ship.coordinates[2], Coordinate(2, 5))

    def test_ship_types(self):
        """Test all ship types have correct sizes."""
        self.assertEqual(ShipType.CARRIER.size, 5)
        self.assertEqual(ShipType.BATTLESHIP.size, 4)
        self.assertEqual(ShipType.CRUISER.size, 3)
        self.assertEqual(ShipType.SUBMARINE.size, 3)
        self.assertEqual(ShipType.DESTROYER.size, 2)

    def test_occupies(self):
        """Test checking if ship occupies a coordinate."""
        ship = Ship(ShipType.BATTLESHIP, Coordinate(3, 2), Orientation.HORIZONTAL)

        # Should occupy
        self.assertTrue(ship.occupies(Coordinate(3, 2)))
        self.assertTrue(ship.occupies(Coordinate(4, 2)))
        self.assertTrue(ship.occupies(Coordinate(5, 2)))
        self.assertTrue(ship.occupies(Coordinate(6, 2)))

        # Should not occupy
        self.assertFalse(ship.occupies(Coordinate(2, 2)))
        self.assertFalse(ship.occupies(Coordinate(7, 2)))
        self.assertFalse(ship.occupies(Coordinate(3, 3)))

    def test_overlaps(self):
        """Test checking if ships overlap."""
        ship1 = Ship(ShipType.CRUISER, Coordinate(3, 3), Orientation.HORIZONTAL)
        # Crosses at (4, 3)
        ship2 = Ship(ShipType.DESTROYER, Coordinate(4, 2), Orientation.VERTICAL)
        # No overlap
        ship3 = Ship(ShipType.DESTROYER, Coordinate(0, 0), Orientation.HORIZONTAL)

        self.assertTrue(ship1.overlaps(ship2))
        self.assertTrue(ship2.overlaps(ship1))
        self.assertFalse(ship1.overlaps(ship3))

    def test_is_within_bounds(self):
        """Test bounds checking."""
        # Valid placements
        ship1 = Ship(ShipType.CARRIER, Coordinate(0, 0), Orientation.HORIZONTAL)
        self.assertTrue(ship1.is_within_bounds())

        # 5+5=10, valid (0-9)
        ship2 = Ship(ShipType.CARRIER, Coordinate(5, 0), Orientation.HORIZONTAL)
        self.assertTrue(ship2.is_within_bounds())

        # Invalid placements
        # 6+5=11, out of bounds
        ship3 = Ship(ShipType.CARRIER, Coordinate(6, 0), Orientation.HORIZONTAL)
        self.assertFalse(ship3.is_within_bounds())

        # 7+4=11, out of bounds
        ship4 = Ship(ShipType.BATTLESHIP, Coordinate(0, 7), Orientation.VERTICAL)
        self.assertFalse(ship4.is_within_bounds())

    def test_register_hit(self):
        """Test registering hits on a ship."""
        ship = Ship(ShipType.CRUISER, Coordinate(0, 0), Orientation.HORIZONTAL)

        # First hit
        self.assertTrue(ship.register_hit(Coordinate(0, 0)))
        self.assertEqual(ship.hit_count, 1)
        self.assertFalse(ship.is_sunk())

        # Same hit again - should return False
        self.assertFalse(ship.register_hit(Coordinate(0, 0)))
        self.assertEqual(ship.hit_count, 1)

        # Hit different coordinate
        self.assertTrue(ship.register_hit(Coordinate(1, 0)))
        self.assertEqual(ship.hit_count, 2)

        # Hit non-ship coordinate - should return False
        self.assertFalse(ship.register_hit(Coordinate(5, 5)))
        self.assertEqual(ship.hit_count, 2)

    def test_is_sunk(self):
        """Test sunk detection."""
        ship = Ship(ShipType.DESTROYER, Coordinate(0, 0), Orientation.HORIZONTAL)

        self.assertFalse(ship.is_sunk())

        ship.register_hit(Coordinate(0, 0))
        self.assertFalse(ship.is_sunk())

        ship.register_hit(Coordinate(1, 0))
        self.assertTrue(ship.is_sunk())

    def test_damage_percentage(self):
        """Test damage percentage calculation."""
        ship = Ship(ShipType.BATTLESHIP, Coordinate(0, 0), Orientation.HORIZONTAL)

        self.assertEqual(ship.damage_percentage(), 0.0)

        ship.register_hit(Coordinate(0, 0))
        self.assertEqual(ship.damage_percentage(), 0.25)

        ship.register_hit(Coordinate(1, 0))
        self.assertEqual(ship.damage_percentage(), 0.5)

    def test_create_ship_factory(self):
        """Test create_ship factory function."""
        ship = create_ship(ShipType.SUBMARINE, 5, 5, horizontal=False)

        self.assertEqual(ship.name, "Submarine")
        self.assertEqual(ship.orientation, Orientation.VERTICAL)
        self.assertEqual(ship.start, Coordinate(5, 5))


if __name__ == '__main__':
    unittest.main()
