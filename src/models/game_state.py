"""Game state management for Battleship."""

from enum import Enum, auto
from typing import Optional, List
from .player import Player


class GamePhase(Enum):
    """Main phases of the game."""
    INITIAL = auto()           # Game just created, no players
    MENU = auto()              # In main menu
    SETUP = auto()             # Ship placement phase
    PLAYING = auto()           # Active gameplay
    GAME_OVER = auto()         # Game finished
    PAUSED = auto()            # Game paused (in-game menu)


class SetupSubPhase(Enum):
    """Sub-phases during ship placement."""
    PLACING_SHIPS_P1 = auto()  # Player 1 placing ships
    PLACING_SHIPS_P2 = auto()  # Player 2 placing ships
    READY = auto()             # Both players ready


class GameState:
    """Manages the overall state of a Battleship game."""

    def __init__(self):
        """Initialize game state."""
        self._phase = GamePhase.MENU
        self._setup_phase = SetupSubPhase.PLACING_SHIPS_P1
        self._player1: Optional[Player] = None
        self._player2: Optional[Player] = None
        self._current_player_index = 0  # 0 or 1
        self._turn_count = 0
        self._winner: Optional[Player] = None
        self._last_action_message = ""
        self._messages: List[str] = []

    @property
    def phase(self) -> GamePhase:
        """Get current game phase."""
        return self._phase

    @property
    def setup_phase(self) -> SetupSubPhase:
        """Get current setup sub-phase."""
        return self._setup_phase

    @property
    def player1(self) -> Optional[Player]:
        """Get player 1."""
        return self._player1

    @property
    def player2(self) -> Optional[Player]:
        """Get player 2."""
        return self._player2

    @property
    def current_player(self) -> Optional[Player]:
        """Get the player whose turn it is."""
        if self._current_player_index == 0:
            return self._player1
        return self._player2

    @property
    def opponent(self) -> Optional[Player]:
        """Get the opponent of the current player."""
        if self._current_player_index == 0:
            return self._player2
        return self._player1

    @property
    def turn_count(self) -> int:
        """Get current turn number."""
        return self._turn_count

    @property
    def winner(self) -> Optional[Player]:
        """Get the winner, if game is over."""
        return self._winner

    @property
    def last_action_message(self) -> str:
        """Get the last action message."""
        return self._last_action_message

    @property
    def is_player1_turn(self) -> bool:
        """Check if it's player 1's turn."""
        return self._current_player_index == 0

    @property
    def is_player2_turn(self) -> bool:
        """Check if it's player 2's turn."""
        return self._current_player_index == 1

    def set_players(self, player1: Player, player2: Player):
        """Set the two players for the game."""
        self._player1 = player1
        self._player2 = player2

    def start_setup(self):
        """Transition to setup phase."""
        self._phase = GamePhase.SETUP
        self._setup_phase = SetupSubPhase.PLACING_SHIPS_P1

    def advance_setup(self):
        """Advance to next setup sub-phase."""
        if self._setup_phase == SetupSubPhase.PLACING_SHIPS_P1:
            self._setup_phase = SetupSubPhase.PLACING_SHIPS_P2
        elif self._setup_phase == SetupSubPhase.PLACING_SHIPS_P2:
            self._setup_phase = SetupSubPhase.READY

    def start_game(self):
        """Transition from setup to playing phase."""
        self._phase = GamePhase.PLAYING
        self._current_player_index = 0
        self._turn_count = 1

    def switch_turn(self):
        """Switch to the other player's turn."""
        self._current_player_index = 1 - self._current_player_index
        if self._current_player_index == 0:
            self._turn_count += 1

    def set_winner(self, winner: Player):
        """Set the winner and transition to game over."""
        self._winner = winner
        self._phase = GamePhase.GAME_OVER

    def pause(self):
        """Pause the game (show in-game menu)."""
        if self._phase == GamePhase.PLAYING:
            self._phase = GamePhase.PAUSED

    def resume(self):
        """Resume from pause."""
        if self._phase == GamePhase.PAUSED:
            self._phase = GamePhase.PLAYING

    def return_to_menu(self):
        """Return to main menu."""
        self._phase = GamePhase.MENU

    def set_message(self, message: str):
        """Set the last action message."""
        self._last_action_message = message
        self._messages.append(message)

    def get_recent_messages(self, count: int = 5) -> List[str]:
        """Get recent action messages."""
        return self._messages[-count:]

    def reset(self):
        """Reset game state for a new game."""
        self._phase = GamePhase.MENU
        self._setup_phase = SetupSubPhase.PLACING_SHIPS_P1
        self._current_player_index = 0
        self._turn_count = 0
        self._winner = None
        self._last_action_message = ""
        self._messages.clear()
        if self._player1:
            self._player1.reset()
        if self._player2:
            self._player2.reset()

    def get_status_text(self) -> str:
        """Get a status text for the current game state."""
        if self._phase == GamePhase.MENU:
            return "Main Menu"
        elif self._phase == GamePhase.SETUP:
            if self._setup_phase == SetupSubPhase.PLACING_SHIPS_P1:
                return f"{self._player1.name}: Place your ships"
            elif self._setup_phase == SetupSubPhase.PLACING_SHIPS_P2:
                return f"{self._player2.name}: Place your ships"
            else:
                return "Ready to start!"
        elif self._phase == GamePhase.PLAYING:
            return f"Turn {self._turn_count}: {self.current_player.name}'s turn"
        elif self._phase == GamePhase.PAUSED:
            return "Game Paused"
        elif self._phase == GamePhase.GAME_OVER:
            return f"Game Over! {self._winner.name} wins!"
        return ""

    def __repr__(self) -> str:
        return f"GameState(phase={self._phase.name}, turn={self._turn_count})"
