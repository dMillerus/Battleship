"""Tests for Coordinate class."""

import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.models.coordinate import Coordinate


class TestCoordinate(unittest.TestCase):
    """Test cases for Coordinate class."""

    def test_create_coordinate(self):
        """Test creating a coordinate with col/row."""
        coord = Coordinate(0, 0)
        self.assertEqual(coord.col, 0)
        self.assertEqual(coord.row, 0)

    def test_coordinate_bounds(self):
        """Test coordinate bounds checking."""
        # Valid coordinates
        self.assertTrue(Coordinate(0, 0).is_valid())
        self.assertTrue(Coordinate(9, 9).is_valid())
        self.assertTrue(Coordinate(5, 5).is_valid())

        # Invalid coordinates
        self.assertFalse(Coordinate(-1, 0).is_valid())
        self.assertFalse(Coordinate(0, -1).is_valid())
        self.assertFalse(Coordinate(10, 0).is_valid())
        self.assertFalse(Coordinate(0, 10).is_valid())

    def test_from_string_valid(self):
        """Test parsing valid coordinate strings."""
        # A1 = (0, 0)
        coord = Coordinate.from_string("A1")
        self.assertIsNotNone(coord)
        self.assertEqual(coord.col, 0)
        self.assertEqual(coord.row, 0)

        # J10 = (9, 9)
        coord = Coordinate.from_string("J10")
        self.assertIsNotNone(coord)
        self.assertEqual(coord.col, 9)
        self.assertEqual(coord.row, 9)

        # E5 = (4, 4)
        coord = Coordinate.from_string("E5")
        self.assertIsNotNone(coord)
        self.assertEqual(coord.col, 4)
        self.assertEqual(coord.row, 4)

        # Lowercase should work too
        coord = Coordinate.from_string("b3")
        self.assertIsNotNone(coord)
        self.assertEqual(coord.col, 1)
        self.assertEqual(coord.row, 2)

    def test_from_string_invalid(self):
        """Test parsing invalid coordinate strings."""
        self.assertIsNone(Coordinate.from_string(""))
        self.assertIsNone(Coordinate.from_string("K1"))  # K is invalid
        self.assertIsNone(Coordinate.from_string("A0"))  # 0 is invalid
        self.assertIsNone(Coordinate.from_string("A11"))  # 11 is invalid
        self.assertIsNone(Coordinate.from_string("AA1"))  # Double letter
        self.assertIsNone(Coordinate.from_string("1A"))  # Wrong order
        self.assertIsNone(Coordinate.from_string(None))

    def test_to_string(self):
        """Test converting coordinate to string."""
        self.assertEqual(Coordinate(0, 0).to_string(), "A1")
        self.assertEqual(Coordinate(9, 9).to_string(), "J10")
        self.assertEqual(Coordinate(4, 4).to_string(), "E5")

    def test_roundtrip(self):
        """Test string to coordinate and back."""
        test_cases = ["A1", "B2", "C3", "J10", "E5", "H8"]
        for s in test_cases:
            coord = Coordinate.from_string(s)
            self.assertEqual(coord.to_string(), s)

    def test_from_tuple(self):
        """Test creating coordinate from tuple."""
        coord = Coordinate.from_tuple((3, 4))
        self.assertEqual(coord.col, 3)
        self.assertEqual(coord.row, 4)

    def test_to_tuple(self):
        """Test converting to tuple."""
        coord = Coordinate(3, 4)
        self.assertEqual(coord.to_tuple(), (3, 4))

    def test_offset(self):
        """Test coordinate offset."""
        coord = Coordinate(5, 5)
        new_coord = coord.offset(1, 2)
        self.assertEqual(new_coord.col, 6)
        self.assertEqual(new_coord.row, 7)

        # Original unchanged
        self.assertEqual(coord.col, 5)
        self.assertEqual(coord.row, 5)

    def test_adjacent(self):
        """Test getting adjacent coordinates."""
        # Center cell has 4 adjacent
        coord = Coordinate(5, 5)
        adjacent = coord.adjacent()
        self.assertEqual(len(adjacent), 4)

        # Corner cell has 2 adjacent
        coord = Coordinate(0, 0)
        adjacent = coord.adjacent()
        self.assertEqual(len(adjacent), 2)

        # Edge cell has 3 adjacent
        coord = Coordinate(0, 5)
        adjacent = coord.adjacent()
        self.assertEqual(len(adjacent), 3)

    def test_equality(self):
        """Test coordinate equality."""
        c1 = Coordinate(3, 4)
        c2 = Coordinate(3, 4)
        c3 = Coordinate(4, 3)

        self.assertEqual(c1, c2)
        self.assertNotEqual(c1, c3)

    def test_hash(self):
        """Test coordinate hashing for use in sets/dicts."""
        coords = {Coordinate(1, 2), Coordinate(1, 2), Coordinate(3, 4)}
        self.assertEqual(len(coords), 2)


if __name__ == '__main__':
    unittest.main()
