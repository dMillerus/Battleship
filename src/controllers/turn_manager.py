"""Turn management for Battleship."""

from typing import Optional

from ..models.coordinate import Coordinate
from ..models.game_state import GamePhase, GameState
from ..models.player import Player
from .attack_processor import AttackOutcome, AttackProcessor, AttackResult


class TurnManager:
    """Manages turn-based gameplay."""

    def __init__(self, game_state: GameState):
        """Initialize turn manager.

        Args:
            game_state: The game state to manage
        """
        self._game_state = game_state

    @property
    def current_player(self) -> Optional[Player]:
        """Get current player."""
        return self._game_state.current_player

    @property
    def opponent(self) -> Optional[Player]:
        """Get opponent of current player."""
        return self._game_state.opponent

    @property
    def turn_count(self) -> int:
        """Get current turn count."""
        return self._game_state.turn_count

    def is_valid_turn(self, player: Player) -> bool:
        """Check if it's the specified player's turn.

        Args:
            player: Player to check

        Returns:
            True if it's this player's turn
        """
        if self._game_state.phase != GamePhase.PLAYING:
            return False
        return self._game_state.current_player is player

    def execute_turn(self, coord: Coordinate) -> tuple[bool, AttackOutcome]:
        """Execute a turn (attack).

        Args:
            coord: Coordinate to attack

        Returns:
            Tuple of (success, attack_outcome)
        """
        if self._game_state.phase != GamePhase.PLAYING:
            return False, AttackOutcome(
                result=AttackResult.INVALID,
                coordinate=coord,
                ship=None,
                message="Game is not in progress",
                is_game_over=False
            )

        current = self._game_state.current_player
        opponent = self._game_state.opponent

        if not current or not opponent:
            return False, AttackOutcome(
                result=AttackResult.INVALID,
                coordinate=coord,
                ship=None,
                message="Players not set",
                is_game_over=False
            )

        # Process the attack on opponent's board
        outcome = AttackProcessor.process_attack(opponent.board, coord)

        # Record shot for current player
        if outcome.result in (AttackResult.HIT, AttackResult.SUNK):
            current.record_shot(was_hit=True)
        elif outcome.result == AttackResult.MISS:
            current.record_shot(was_hit=False)

        # Update game state message
        self._game_state.set_message(outcome.message)

        # Check for game over
        if outcome.is_game_over:
            self._game_state.set_winner(current)
            return True, outcome

        # Switch turns (only for valid attacks)
        if outcome.result in (AttackResult.HIT, AttackResult.MISS, AttackResult.SUNK):
            self._game_state.switch_turn()

        return True, outcome

    def skip_turn(self):
        """Skip the current player's turn (for testing/debug)."""
        if self._game_state.phase == GamePhase.PLAYING:
            self._game_state.switch_turn()

    def get_turn_info(self) -> dict:
        """Get information about the current turn.

        Returns:
            Dictionary with turn information
        """
        current_player = self._game_state.current_player
        opponent = self._game_state.opponent
        winner = self._game_state.winner
        return {
            'turn_number': self._game_state.turn_count,
            'current_player': current_player.name if current_player else None,
            'opponent': opponent.name if opponent else None,
            'phase': self._game_state.phase.name,
            'is_game_over': self._game_state.phase == GamePhase.GAME_OVER,
            'winner': winner.name if winner else None
        }
