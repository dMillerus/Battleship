"""Player class for Battleship."""

from enum import Enum
from typing import Optional
from .board import GameBoard
from .coordinate import Coordinate


class PlayerType(Enum):
    """Type of player."""
    HUMAN = "human"
    AI_EASY = "ai_easy"
    AI_NORMAL = "ai_normal"
    AI_HARD = "ai_hard"


class Player:
    """Represents a player in the Battleship game."""

    def __init__(self, name: str, player_type: PlayerType = PlayerType.HUMAN):
        """Initialize a player.

        Args:
            name: Player's display name
            player_type: Type of player (human or AI level)
        """
        self._name = name
        self._player_type = player_type
        self._board = GameBoard()
        self._shots_fired = 0
        self._hits = 0
        self._ready = False  # Ships placed and ready to play

    @property
    def name(self) -> str:
        """Get player's name."""
        return self._name

    @property
    def player_type(self) -> PlayerType:
        """Get player type."""
        return self._player_type

    @property
    def is_human(self) -> bool:
        """Check if this is a human player."""
        return self._player_type == PlayerType.HUMAN

    @property
    def is_ai(self) -> bool:
        """Check if this is an AI player."""
        return self._player_type != PlayerType.HUMAN

    @property
    def board(self) -> GameBoard:
        """Get player's game board."""
        return self._board

    @property
    def shots_fired(self) -> int:
        """Get total shots fired."""
        return self._shots_fired

    @property
    def hits(self) -> int:
        """Get number of successful hits."""
        return self._hits

    @property
    def accuracy(self) -> float:
        """Get hit accuracy (0.0 to 1.0)."""
        if self._shots_fired == 0:
            return 0.0
        return self._hits / self._shots_fired

    @property
    def is_ready(self) -> bool:
        """Check if player has finished ship placement."""
        return self._ready

    @property
    def ships_remaining(self) -> int:
        """Get number of ships not sunk."""
        return self._board.ships_remaining

    @property
    def is_defeated(self) -> bool:
        """Check if all ships have been sunk."""
        return self._board.all_ships_sunk

    def set_ready(self, ready: bool = True):
        """Set player's ready status."""
        self._ready = ready

    def record_shot(self, was_hit: bool):
        """Record a shot fired by this player.

        Args:
            was_hit: True if the shot was a hit
        """
        self._shots_fired += 1
        if was_hit:
            self._hits += 1

    def reset(self):
        """Reset player for a new game."""
        self._board.reset()
        self._shots_fired = 0
        self._hits = 0
        self._ready = False

    def get_stats(self) -> dict:
        """Get player statistics.

        Returns:
            Dictionary with player stats
        """
        return {
            'name': self._name,
            'type': self._player_type.value,
            'shots_fired': self._shots_fired,
            'hits': self._hits,
            'accuracy': f"{self.accuracy * 100:.1f}%",
            'ships_remaining': self.ships_remaining,
            'ships_lost': self._board.total_ships - self.ships_remaining
        }

    def __repr__(self) -> str:
        return f"Player({self._name}, {self._player_type.value})"

    def __str__(self) -> str:
        return self._name
