"""Tests for AI strategies."""

import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.ai.random_ai import RandomAI
from src.ai.probability_ai import ProbabilityAI
from src.models.board import GameBoard
from src.models.ship import ShipType, Orientation
from src.models.coordinate import Coordinate


class TestRandomAI(unittest.TestCase):
    """Test cases for RandomAI."""

    def setUp(self):
        """Set up test fixtures."""
        self.board = GameBoard()
        self.ai = RandomAI(seed=42)  # Fixed seed for reproducibility

    def test_get_next_attack_returns_valid(self):
        """Test that AI returns valid coordinates."""
        for _ in range(10):
            coord = self.ai.get_next_attack(self.board)
            self.assertTrue(coord.is_valid())

    def test_attack_unattacked_cell(self):
        """Test that AI attacks unattacked cells."""
        coord = self.ai.get_next_attack(self.board)

        # Attack the cell
        self.board.receive_attack(coord)

        # AI should not return same cell
        for _ in range(50):
            new_coord = self.ai.get_next_attack(self.board)
            self.assertNotEqual(coord, new_coord)

    def test_handles_limited_options(self):
        """Test AI behavior when few cells remain."""
        # Attack most of the board
        for row in range(10):
            for col in range(9):  # Leave column 9
                self.board.receive_attack(Coordinate(col, row))

        # AI should attack from column 9
        coord = self.ai.get_next_attack(self.board)
        self.assertEqual(coord.col, 9)

    def test_reset(self):
        """Test AI reset."""
        self.ai.record_attack_result(Coordinate(0, 0), was_hit=True)
        self.ai.reset()
        # No assertion needed - just verify no exception


class TestProbabilityAI(unittest.TestCase):
    """Test cases for ProbabilityAI."""

    def setUp(self):
        """Set up test fixtures."""
        self.board = GameBoard()
        # Place a ship for testing
        self.board.place_ship(
            ShipType.CRUISER,
            Coordinate(3, 3),
            Orientation.HORIZONTAL
        )
        self.ai = ProbabilityAI(difficulty="normal")

    def test_get_next_attack_returns_valid(self):
        """Test that AI returns valid coordinates."""
        for _ in range(10):
            coord = self.ai.get_next_attack(self.board)
            self.assertTrue(coord.is_valid())

    def test_hunt_mode_uses_checkerboard(self):
        """Test that normal difficulty uses checkerboard pattern."""
        coords = []
        for _ in range(20):
            coord = self.ai.get_next_attack(self.board)
            coords.append(coord)
            self.board.receive_attack(coord)
            self.ai.record_attack_result(coord, was_hit=False)

        # Most attacks should be on checkerboard pattern
        checkerboard_count = sum(
            1 for c in coords if (c.col + c.row) % 2 == 0
        )
        self.assertGreater(checkerboard_count, 10)

    def test_target_mode_after_hit(self):
        """Test that AI enters target mode after a hit."""
        # Make a hit
        hit_coord = Coordinate(3, 3)  # Start of the cruiser
        self.board.receive_attack(hit_coord)
        self.ai.record_attack_result(hit_coord, was_hit=True, was_sunk=False)

        # Next attacks should be adjacent
        next_coord = self.ai.get_next_attack(self.board)

        # Should be adjacent to the hit
        is_adjacent = (
            (abs(next_coord.col - hit_coord.col) == 1 and next_coord.row == hit_coord.row) or
            (abs(next_coord.row - hit_coord.row) == 1 and next_coord.col == hit_coord.col)
        )
        self.assertTrue(is_adjacent)

    def test_clears_targets_after_sunk(self):
        """Test that AI clears target queue after sinking a ship."""
        # Simulate hitting and sinking
        self.ai.record_attack_result(Coordinate(3, 3), was_hit=True, was_sunk=False)
        self.ai.record_attack_result(Coordinate(4, 3), was_hit=True, was_sunk=False)
        self.ai.record_attack_result(Coordinate(5, 3), was_hit=True, was_sunk=True)

        # Target queue should be cleared
        self.assertEqual(len(self.ai._target_queue), 0)

    def test_hard_mode_uses_probability(self):
        """Test that hard difficulty uses probability calculations."""
        hard_ai = ProbabilityAI(difficulty="hard")

        # Hard AI should still return valid coordinates
        coord = hard_ai.get_next_attack(self.board)
        self.assertTrue(coord.is_valid())


if __name__ == '__main__':
    unittest.main()
