"""Tests for AttackProcessor."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.controllers.attack_processor import AttackProcessor, AttackResult
from src.models.board import GameBoard
from src.models.coordinate import Coordinate
from src.models.ship import Orientation, ShipType


class TestAttackProcessor(unittest.TestCase):
    """Test cases for AttackProcessor."""

    def setUp(self):
        """Set up test fixtures."""
        self.board = GameBoard()
        # Place a destroyer at A1-B1
        self.board.place_ship(
            ShipType.DESTROYER,
            Coordinate(0, 0),
            Orientation.HORIZONTAL
        )

    def test_attack_hit(self):
        """Test processing a hit attack."""
        outcome = AttackProcessor.process_attack(self.board, Coordinate(0, 0))

        self.assertEqual(outcome.result, AttackResult.HIT)
        self.assertEqual(outcome.coordinate, Coordinate(0, 0))
        self.assertIsNotNone(outcome.ship)
        self.assertIn("HIT", outcome.message)
        self.assertFalse(outcome.is_game_over)

    def test_attack_miss(self):
        """Test processing a miss attack."""
        outcome = AttackProcessor.process_attack(self.board, Coordinate(5, 5))

        self.assertEqual(outcome.result, AttackResult.MISS)
        self.assertIsNone(outcome.ship)
        self.assertIn("MISS", outcome.message)
        self.assertFalse(outcome.is_game_over)

    def test_attack_sunk(self):
        """Test processing an attack that sinks a ship."""
        # First hit
        AttackProcessor.process_attack(self.board, Coordinate(0, 0))

        # Sinking hit
        outcome = AttackProcessor.process_attack(self.board, Coordinate(1, 0))

        self.assertEqual(outcome.result, AttackResult.SUNK)
        self.assertIsNotNone(outcome.ship)
        self.assertIn("SUNK", outcome.message)
        self.assertIn("Destroyer", outcome.message)

    def test_attack_game_over(self):
        """Test detecting game over when last ship sunk."""
        # Sink the only ship
        AttackProcessor.process_attack(self.board, Coordinate(0, 0))
        outcome = AttackProcessor.process_attack(self.board, Coordinate(1, 0))

        self.assertEqual(outcome.result, AttackResult.SUNK)
        self.assertTrue(outcome.is_game_over)

    def test_attack_already_attacked(self):
        """Test attacking same cell twice."""
        # First attack
        AttackProcessor.process_attack(self.board, Coordinate(0, 0))

        # Second attack same cell
        outcome = AttackProcessor.process_attack(self.board, Coordinate(0, 0))

        self.assertEqual(outcome.result, AttackResult.ALREADY_ATTACKED)
        self.assertIn("Already", outcome.message)

    def test_attack_invalid_coordinate(self):
        """Test attacking invalid coordinate."""
        outcome = AttackProcessor.process_attack(self.board, Coordinate(15, 15))

        self.assertEqual(outcome.result, AttackResult.INVALID)

    def test_is_valid_attack(self):
        """Test attack validation helper."""
        # Valid attack
        self.assertTrue(AttackProcessor.is_valid_attack(self.board, Coordinate(5, 5)))

        # Attack it
        self.board.receive_attack(Coordinate(5, 5))

        # No longer valid
        self.assertFalse(AttackProcessor.is_valid_attack(self.board, Coordinate(5, 5)))

    def test_get_attack_stats(self):
        """Test attack statistics."""
        # Initial stats
        stats = AttackProcessor.get_attack_stats(self.board)
        self.assertEqual(stats['total_attacks'], 0)
        self.assertEqual(stats['cells_remaining'], 100)

        # After some attacks
        AttackProcessor.process_attack(self.board, Coordinate(0, 0))  # Hit
        AttackProcessor.process_attack(self.board, Coordinate(5, 5))  # Miss

        stats = AttackProcessor.get_attack_stats(self.board)
        self.assertEqual(stats['total_attacks'], 2)
        self.assertEqual(stats['hits'], 1)
        self.assertEqual(stats['misses'], 1)
        self.assertEqual(stats['accuracy'], 0.5)


if __name__ == '__main__':
    unittest.main()
