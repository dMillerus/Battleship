"""Probability-based AI with hunt/target mode for Battleship."""

import random
from typing import List, Set, Optional, Tuple
from collections import deque
from ..models.coordinate import Coordinate
from ..models.board import GameBoard
from ..models.cell import CellState
from ..utils.constants import GRID_SIZE, SHIPS
from .ai_strategy import AIStrategy


class ProbabilityAI(AIStrategy):
    """AI that uses probability distribution and hunt/target modes.

    In hunt mode, uses probability distribution or checkerboard pattern.
    In target mode, attacks adjacent cells after hits.
    """

    def __init__(self, difficulty: str = "normal"):
        """Initialize probability AI.

        Args:
            difficulty: "normal" or "hard" - affects decision quality
        """
        super().__init__()
        self._difficulty = difficulty
        self._target_queue: deque = deque()
        self._current_targets: Set[Coordinate] = set()
        self._hit_chain: List[Coordinate] = []
        self._orientation_known = False
        self._ship_sizes = [size for _, size in SHIPS]

    def get_next_attack(self, opponent_board: GameBoard) -> Coordinate:
        """Get next attack using hunt/target strategy.

        Args:
            opponent_board: The opponent's board

        Returns:
            Coordinate to attack
        """
        valid_targets = self.get_valid_targets(opponent_board)

        if not valid_targets:
            raise ValueError("No valid targets remaining")

        # Target mode: we have hits to follow up
        if self._target_queue:
            return self._get_target_mode_attack(valid_targets)

        # Hunt mode: search for ships
        return self._get_hunt_mode_attack(opponent_board, valid_targets)

    def _get_target_mode_attack(self, valid_targets: List[Coordinate]) -> Coordinate:
        """Get attack in target mode (following up on hits).

        Args:
            valid_targets: List of valid target coordinates

        Returns:
            Coordinate to attack
        """
        valid_set = set(valid_targets)

        # Try targets from queue
        while self._target_queue:
            target = self._target_queue.popleft()
            if target in valid_set:
                return target

        # Queue exhausted, fall back to hunt mode
        return random.choice(valid_targets)

    def _get_hunt_mode_attack(self, opponent_board: GameBoard,
                               valid_targets: List[Coordinate]) -> Coordinate:
        """Get attack in hunt mode (searching for ships).

        Args:
            opponent_board: The opponent's board
            valid_targets: List of valid target coordinates

        Returns:
            Coordinate to attack
        """
        if self._difficulty == "hard":
            # Use probability distribution
            return self._probability_based_attack(opponent_board, valid_targets)
        else:
            # Use checkerboard pattern for efficiency
            return self._checkerboard_attack(valid_targets)

    def _checkerboard_attack(self, valid_targets: List[Coordinate]) -> Coordinate:
        """Attack using checkerboard pattern.

        Args:
            valid_targets: List of valid coordinates

        Returns:
            Coordinate on checkerboard pattern, or random if none available
        """
        # Checkerboard cells (like a chess board - only black or white squares)
        checkerboard = [
            coord for coord in valid_targets
            if (coord.col + coord.row) % 2 == 0
        ]

        if checkerboard:
            return random.choice(checkerboard)
        return random.choice(valid_targets)

    def _probability_based_attack(self, opponent_board: GameBoard,
                                   valid_targets: List[Coordinate]) -> Coordinate:
        """Attack based on probability distribution.

        Args:
            opponent_board: The opponent's board
            valid_targets: List of valid coordinates

        Returns:
            Coordinate with highest probability of containing a ship
        """
        # Calculate probability for each cell
        probs = self._calculate_probabilities(opponent_board, valid_targets)

        if not probs:
            return random.choice(valid_targets)

        # Get highest probability cells
        max_prob = max(probs.values())
        best_cells = [coord for coord, prob in probs.items() if prob == max_prob]

        return random.choice(best_cells)

    def _calculate_probabilities(self, opponent_board: GameBoard,
                                  valid_targets: List[Coordinate]) -> dict:
        """Calculate probability of each cell containing a ship.

        Args:
            opponent_board: The opponent's board
            valid_targets: List of valid coordinates

        Returns:
            Dictionary mapping coordinates to probability scores
        """
        probs = {coord: 0 for coord in valid_targets}
        valid_set = set(valid_targets)

        # Get remaining ship sizes
        sunk_ships = [ship for ship in opponent_board.ships if ship.is_sunk()]
        sunk_sizes = [ship.size for ship in sunk_ships]
        remaining_sizes = self._ship_sizes.copy()
        for size in sunk_sizes:
            if size in remaining_sizes:
                remaining_sizes.remove(size)

        if not remaining_sizes:
            return probs

        # For each ship size, count placements
        for size in remaining_sizes:
            # Horizontal placements
            for row in range(GRID_SIZE):
                for col in range(GRID_SIZE - size + 1):
                    cells = [Coordinate(col + i, row) for i in range(size)]
                    if all(c in valid_set or opponent_board.get_cell_state(c) == CellState.HIT
                           for c in cells):
                        for c in cells:
                            if c in probs:
                                probs[c] += 1

            # Vertical placements
            for col in range(GRID_SIZE):
                for row in range(GRID_SIZE - size + 1):
                    cells = [Coordinate(col, row + i) for i in range(size)]
                    if all(c in valid_set or opponent_board.get_cell_state(c) == CellState.HIT
                           for c in cells):
                        for c in cells:
                            if c in probs:
                                probs[c] += 1

        return probs

    def record_attack_result(self, coord: Coordinate, was_hit: bool, was_sunk: bool = False):
        """Record attack result and update target queue.

        Args:
            coord: Attacked coordinate
            was_hit: True if hit
            was_sunk: True if ship was sunk
        """
        super().record_attack_result(coord, was_hit, was_sunk)

        if was_hit and not was_sunk:
            # Add adjacent cells to target queue
            self._hit_chain.append(coord)
            self._add_adjacent_targets(coord)

            # If we have multiple hits in a line, prioritize that direction
            if len(self._hit_chain) >= 2:
                self._prioritize_direction()

        elif was_sunk:
            # Clear target queue and hit chain
            self._target_queue.clear()
            self._hit_chain.clear()
            self._orientation_known = False

    def _add_adjacent_targets(self, coord: Coordinate):
        """Add adjacent cells to target queue.

        Args:
            coord: Center coordinate
        """
        for adj in coord.adjacent():
            if adj not in self._attacked_coords and adj not in self._current_targets:
                self._target_queue.append(adj)
                self._current_targets.add(adj)

    def _prioritize_direction(self):
        """Prioritize targets along the line of hits."""
        if len(self._hit_chain) < 2:
            return

        # Determine orientation from hit chain
        first = self._hit_chain[0]
        last = self._hit_chain[-1]

        if first.col == last.col:
            # Vertical ship
            col = first.col
            min_row = min(h.row for h in self._hit_chain)
            max_row = max(h.row for h in self._hit_chain)

            # Prioritize extending the line
            priority_targets = []
            if min_row > 0:
                priority_targets.append(Coordinate(col, min_row - 1))
            if max_row < GRID_SIZE - 1:
                priority_targets.append(Coordinate(col, max_row + 1))

            self._reorder_queue(priority_targets)

        elif first.row == last.row:
            # Horizontal ship
            row = first.row
            min_col = min(h.col for h in self._hit_chain)
            max_col = max(h.col for h in self._hit_chain)

            priority_targets = []
            if min_col > 0:
                priority_targets.append(Coordinate(min_col - 1, row))
            if max_col < GRID_SIZE - 1:
                priority_targets.append(Coordinate(max_col + 1, row))

            self._reorder_queue(priority_targets)

    def _reorder_queue(self, priority: List[Coordinate]):
        """Move priority targets to front of queue.

        Args:
            priority: List of coordinates to prioritize
        """
        new_queue = deque()

        # Add priority targets first
        for coord in priority:
            if coord in self._current_targets:
                new_queue.append(coord)

        # Add remaining targets
        for coord in self._target_queue:
            if coord not in priority:
                new_queue.append(coord)

        self._target_queue = new_queue

    def reset(self):
        """Reset AI state for a new game."""
        super().reset()
        self._target_queue.clear()
        self._current_targets.clear()
        self._hit_chain.clear()
        self._orientation_known = False

    @property
    def name(self) -> str:
        if self._difficulty == "hard":
            return "Hard AI"
        return "Normal AI"
