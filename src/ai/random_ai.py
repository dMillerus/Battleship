"""Random AI strategy for Battleship."""

import random
from typing import List
from ..models.coordinate import Coordinate
from ..models.board import GameBoard
from .ai_strategy import AIStrategy


class RandomAI(AIStrategy):
    """Simple AI that attacks random valid coordinates."""

    def __init__(self, seed: int = None):
        """Initialize random AI.

        Args:
            seed: Optional random seed for reproducibility
        """
        super().__init__()
        if seed is not None:
            random.seed(seed)

    def get_next_attack(self, opponent_board: GameBoard) -> Coordinate:
        """Select a random unattacked coordinate.

        Args:
            opponent_board: The opponent's board

        Returns:
            Random valid coordinate to attack
        """
        valid_targets = self.get_valid_targets(opponent_board)

        if not valid_targets:
            # Should not happen in normal gameplay
            raise ValueError("No valid targets remaining")

        return random.choice(valid_targets)

    @property
    def name(self) -> str:
        return "Random AI"
