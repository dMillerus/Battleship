"""Main renderer for Battleship game."""

import pygame
from typing import Optional, Tuple
from .grid_view import GridView
from .menu_view import MenuView, MenuItem
from .hud_view import HUDView
from ..models.game_state import GameState, GamePhase, SetupSubPhase
from ..models.coordinate import Coordinate
from ..models.ship import Orientation
from ..controllers.game_controller import GameController
from ..utils.font_manager import FontManager
from ..utils.sound_manager import SoundManager
from ..utils.constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, FPS, COLOR_BACKGROUND,
    GRID_OFFSET_X, GRID_OFFSET_Y, TARGET_GRID_OFFSET_X,
    GRID_SIZE, CELL_SIZE, COLOR_TEXT, FONT_SIZE_LARGE
)


class Renderer:
    """Main game renderer that coordinates all view components."""

    def __init__(self):
        """Initialize the renderer."""
        pygame.init()
        pygame.display.set_caption("Battleship")

        self._screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self._clock = pygame.time.Clock()

        self._font_manager = FontManager()
        self._sound_manager = SoundManager()

        self._grid_view = GridView(self._font_manager)
        self._menu_view = MenuView(self._font_manager, self._sound_manager)
        self._hud_view = HUDView(self._font_manager)

        self._running = True
        self._game_controller: Optional[GameController] = None

        # Menu state
        self._current_menu = "main"
        self._showing_rules = False

    @property
    def running(self) -> bool:
        """Check if renderer is still running."""
        return self._running

    @property
    def sound_manager(self) -> SoundManager:
        """Get sound manager."""
        return self._sound_manager

    def set_game_controller(self, controller: GameController):
        """Set the game controller.

        Args:
            controller: GameController instance
        """
        self._game_controller = controller

    def setup_main_menu(self):
        """Setup the main menu."""
        self._current_menu = "main"
        items = [
            MenuItem("New Game vs AI", self._start_vs_ai),
            MenuItem("New Game vs Player", self._start_vs_player),
            MenuItem("How to Play", self._show_rules),
            MenuItem("Options", self._show_options),
            MenuItem("Quit", self._quit_game)
        ]
        self._menu_view.set_menu("BATTLESHIP", items, "Naval Combat Strategy Game")

    def setup_pause_menu(self):
        """Setup the in-game pause menu."""
        self._current_menu = "pause"
        items = [
            MenuItem("Resume", self._resume_game),
            MenuItem("Restart", self._restart_game),
            MenuItem("Main Menu", self._return_to_menu)
        ]
        self._menu_view.set_menu("PAUSED", items)

    def setup_difficulty_menu(self):
        """Setup AI difficulty selection menu."""
        self._current_menu = "difficulty"
        items = [
            MenuItem("Easy", lambda: self._start_game_with_ai("easy")),
            MenuItem("Normal", lambda: self._start_game_with_ai("normal")),
            MenuItem("Hard", lambda: self._start_game_with_ai("hard")),
            MenuItem("Back", self.setup_main_menu)
        ]
        self._menu_view.set_menu("Select Difficulty", items)

    def setup_options_menu(self):
        """Setup options menu."""
        self._current_menu = "options"
        items = [
            MenuItem("Toggle Sound", self._toggle_sound),
            MenuItem("Volume Up", self._volume_up),
            MenuItem("Back", self.setup_main_menu)
        ]
        self._menu_view.set_menu("Options", items)

    def _start_vs_ai(self):
        """Start game vs AI - show difficulty selection."""
        self.setup_difficulty_menu()

    def _start_vs_player(self):
        """Start game vs another human player."""
        if self._game_controller:
            from ..models.player import PlayerType
            self._game_controller.new_game("Player 1", "Player 2", PlayerType.HUMAN)

    def _start_game_with_ai(self, difficulty: str):
        """Start game with AI at specified difficulty."""
        if self._game_controller:
            from ..models.player import PlayerType
            if difficulty == "easy":
                ai_type = PlayerType.AI_EASY
            elif difficulty == "hard":
                ai_type = PlayerType.AI_HARD
            else:
                ai_type = PlayerType.AI_NORMAL
            self._game_controller.new_game("Player", f"AI ({difficulty.title()})", ai_type)

    def _show_rules(self):
        """Show rules screen."""
        self._showing_rules = True

    def _show_options(self):
        """Show options screen."""
        self.setup_options_menu()

    def _toggle_sound(self):
        """Toggle sound on/off."""
        enabled = self._sound_manager.toggle_enabled()
        if enabled:
            self._sound_manager.play(SoundManager.MENU_SELECT)

    def _volume_up(self):
        """Increase volume."""
        new_vol = min(1.0, self._sound_manager.volume + 0.1)
        self._sound_manager.set_volume(new_vol)
        self._sound_manager.play(SoundManager.MENU_SELECT)

    def _resume_game(self):
        """Resume paused game."""
        if self._game_controller:
            self._game_controller.resume_game()

    def _restart_game(self):
        """Restart the current game."""
        if self._game_controller:
            self._game_controller.restart_game()

    def _return_to_menu(self):
        """Return to main menu."""
        if self._game_controller:
            self._game_controller.return_to_menu()
        self.setup_main_menu()

    def _quit_game(self):
        """Quit the game."""
        self._running = False

    def handle_events(self) -> bool:
        """Handle pygame events.

        Returns:
            False if quit event received
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._running = False
                return False

            if not self._game_controller:
                continue

            game_state = self._game_controller.game_state

            # Handle rules screen
            if self._showing_rules:
                if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                    self._showing_rules = False
                continue

            # Menu handling
            if game_state.phase == GamePhase.MENU:
                self._handle_menu_event(event)

            # Pause menu handling
            elif game_state.phase == GamePhase.PAUSED:
                self._handle_menu_event(event)
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self._resume_game()

            # Setup phase handling
            elif game_state.phase == GamePhase.SETUP:
                self._handle_setup_event(event)

            # Playing phase handling
            elif game_state.phase == GamePhase.PLAYING:
                self._handle_playing_event(event)

            # Game over handling
            elif game_state.phase == GamePhase.GAME_OVER:
                self._handle_game_over_event(event)

        return self._running

    def _handle_menu_event(self, event):
        """Handle menu input events."""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self._menu_view.move_selection(-1)
            elif event.key == pygame.K_DOWN:
                self._menu_view.move_selection(1)
            elif event.key == pygame.K_RETURN:
                self._menu_view.select_current()
            elif event.key == pygame.K_ESCAPE:
                if self._current_menu != "main":
                    self.setup_main_menu()

        elif event.type == pygame.MOUSEMOTION:
            self._menu_view.handle_mouse_move(event.pos)

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                self._menu_view.handle_click(event.pos)

    def _handle_setup_event(self, event):
        """Handle ship placement events."""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self._game_controller.pause_game()
                self.setup_pause_menu()
            elif event.key == pygame.K_r:
                self._game_controller.toggle_orientation()
                self._sound_manager.play(SoundManager.MENU_SELECT)
            elif event.key == pygame.K_a:
                # Auto-place ships
                if self._game_controller.auto_place_current_player_ships():
                    self._sound_manager.play(SoundManager.SHIP_PLACED)

        elif event.type == pygame.MOUSEMOTION:
            coord = self._grid_view.screen_to_grid(
                event.pos[0], event.pos[1],
                GRID_OFFSET_X, GRID_OFFSET_Y
            )
            self._grid_view.set_hover(coord)

            if coord and self._game_controller.current_ship_to_place:
                preview = self._game_controller.get_placement_preview(coord)
                valid, _ = self._game_controller.validate_ship_placement(coord)
                self._grid_view.set_placement_preview(preview, valid)
            else:
                self._grid_view.clear_preview()

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 3:  # Right click - rotate
                self._game_controller.toggle_orientation()
                self._sound_manager.play(SoundManager.MENU_SELECT)
                # Update preview
                coord = self._grid_view.screen_to_grid(
                    event.pos[0], event.pos[1],
                    GRID_OFFSET_X, GRID_OFFSET_Y
                )
                if coord and self._game_controller.current_ship_to_place:
                    preview = self._game_controller.get_placement_preview(coord)
                    valid, _ = self._game_controller.validate_ship_placement(coord)
                    self._grid_view.set_placement_preview(preview, valid)

            elif event.button == 1:  # Left click - place
                coord = self._grid_view.screen_to_grid(
                    event.pos[0], event.pos[1],
                    GRID_OFFSET_X, GRID_OFFSET_Y
                )
                if coord:
                    success, msg = self._game_controller.place_ship(coord)
                    if success:
                        self._sound_manager.play(SoundManager.SHIP_PLACED)
                        self._grid_view.clear_preview()
                    else:
                        self._sound_manager.play(SoundManager.ERROR)
                        self._hud_view.set_message(msg, 2.0)

    def _handle_playing_event(self, event):
        """Handle gameplay events."""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self._game_controller.pause_game()
                self.setup_pause_menu()

        elif event.type == pygame.MOUSEMOTION:
            # Hover on target grid
            coord = self._grid_view.screen_to_grid(
                event.pos[0], event.pos[1],
                TARGET_GRID_OFFSET_X, GRID_OFFSET_Y
            )
            self._grid_view.set_hover(coord)

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                # Attack on target grid
                coord = self._grid_view.screen_to_grid(
                    event.pos[0], event.pos[1],
                    TARGET_GRID_OFFSET_X, GRID_OFFSET_Y
                )
                if coord:
                    self._execute_attack(coord)

    def _execute_attack(self, coord: Coordinate):
        """Execute an attack and play sounds."""
        from ..controllers.attack_processor import AttackResult

        success, outcome = self._game_controller.process_attack(coord)

        if success:
            if outcome.result == AttackResult.HIT:
                self._sound_manager.play(SoundManager.HIT)
                self._hud_view.set_message("HIT!", 1.5)
            elif outcome.result == AttackResult.MISS:
                self._sound_manager.play(SoundManager.MISS)
                self._hud_view.set_message("MISS", 1.0)
            elif outcome.result == AttackResult.SUNK:
                self._sound_manager.play(SoundManager.SUNK)
                self._hud_view.set_message(f"{outcome.ship.name} SUNK!", 2.0)

            # Check for game over
            if outcome.is_game_over:
                self._sound_manager.play(SoundManager.VICTORY)

    def _handle_game_over_event(self, event):
        """Handle game over events."""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                self._restart_game()
            elif event.key == pygame.K_ESCAPE:
                self._return_to_menu()

    def update(self, dt: float):
        """Update game state.

        Args:
            dt: Delta time in seconds
        """
        self._grid_view.update(dt)
        self._hud_view.update(dt)

        # Handle AI turns
        if self._game_controller:
            game_state = self._game_controller.game_state
            if game_state.phase == GamePhase.PLAYING:
                current = game_state.current_player
                if current and current.is_ai:
                    self._execute_ai_turn()

    def _execute_ai_turn(self):
        """Execute an AI player's turn."""
        from ..ai.random_ai import RandomAI
        from ..ai.probability_ai import ProbabilityAI
        from ..models.player import PlayerType
        from ..controllers.attack_processor import AttackResult

        game_state = self._game_controller.game_state
        current = game_state.current_player
        opponent = game_state.opponent

        if not current or not opponent:
            return

        # Select AI strategy based on player type
        if current.player_type == PlayerType.AI_EASY:
            ai = RandomAI()
        elif current.player_type == PlayerType.AI_HARD:
            ai = ProbabilityAI(difficulty="hard")
        else:
            ai = ProbabilityAI(difficulty="normal")

        # Get AI's attack
        coord = ai.get_next_attack(opponent.board)

        # Small delay for visual feedback (handled by pygame.time.wait)
        pygame.time.wait(500)

        # Execute attack
        success, outcome = self._game_controller.process_attack(coord)

        if success:
            # Record result for AI learning
            was_hit = outcome.result in (AttackResult.HIT, AttackResult.SUNK)
            was_sunk = outcome.result == AttackResult.SUNK
            ai.record_attack_result(coord, was_hit, was_sunk)

            # Play sounds
            if outcome.result == AttackResult.HIT:
                self._sound_manager.play(SoundManager.HIT)
            elif outcome.result == AttackResult.MISS:
                self._sound_manager.play(SoundManager.MISS)
            elif outcome.result == AttackResult.SUNK:
                self._sound_manager.play(SoundManager.SUNK)

            if outcome.is_game_over:
                self._sound_manager.play(SoundManager.DEFEAT)

    def render(self):
        """Render the current frame."""
        if not self._game_controller:
            self._screen.fill(COLOR_BACKGROUND)
            pygame.display.flip()
            return

        game_state = self._game_controller.game_state

        # Clear screen
        self._screen.fill(COLOR_BACKGROUND)

        # Render based on game phase
        if self._showing_rules:
            self._menu_view.draw_rules_screen(self._screen)

        elif game_state.phase == GamePhase.MENU:
            self._menu_view.draw(self._screen)

        elif game_state.phase == GamePhase.PAUSED:
            # Draw game in background
            self._draw_game_view()
            # Draw darkening overlay
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
            overlay.fill((0, 0, 0))
            overlay.set_alpha(128)
            self._screen.blit(overlay, (0, 0))
            # Draw pause menu
            self._menu_view.draw(self._screen)

        elif game_state.phase == GamePhase.SETUP:
            self._draw_setup_view()

        elif game_state.phase in (GamePhase.PLAYING, GamePhase.GAME_OVER):
            self._draw_game_view()

        # Draw HUD
        if game_state.phase in (GamePhase.SETUP, GamePhase.PLAYING, GamePhase.GAME_OVER):
            self._hud_view.draw(self._screen, game_state)

        pygame.display.flip()

    def _draw_setup_view(self):
        """Draw the ship placement view."""
        game_state = self._game_controller.game_state
        player = self._game_controller.get_current_placing_player()

        if not player:
            return

        # Draw player's grid
        self._grid_view.draw(
            self._screen, player.board,
            GRID_OFFSET_X, GRID_OFFSET_Y,
            hide_ships=False,
            title=f"{player.name}'s Fleet"
        )

        # Draw current ship info
        ship_type = self._game_controller.current_ship_to_place
        if ship_type:
            orientation = self._game_controller.current_orientation.value
            self._hud_view.draw_ship_to_place(
                self._screen, ship_type, orientation,
                TARGET_GRID_OFFSET_X, GRID_OFFSET_Y
            )

            # Draw ships remaining to place
            remaining = self._game_controller.get_ships_to_place()
            y = GRID_OFFSET_Y + 60
            for st in remaining:
                text = f"- {st.display_name} ({st.size})"
                surface = self._font_manager.render_text(
                    text, 16, COLOR_TEXT if st == ship_type else (100, 100, 100)
                )
                if surface:
                    self._screen.blit(surface, (TARGET_GRID_OFFSET_X, y))
                y += 22

    def _draw_game_view(self):
        """Draw the main game view with both grids."""
        game_state = self._game_controller.game_state
        current = game_state.current_player
        opponent = game_state.opponent

        if not current or not opponent:
            return

        # Draw player's ocean (own ships, opponent's attacks)
        self._grid_view.draw(
            self._screen, current.board,
            GRID_OFFSET_X, GRID_OFFSET_Y,
            hide_ships=False,
            title="Your Fleet"
        )

        # Draw target grid (attacks on opponent, ships hidden)
        # Create a separate grid view for target without hover on player grid
        target_hover = self._grid_view._hover_coord
        self._grid_view._hover_coord = None

        self._grid_view.draw(
            self._screen, opponent.board,
            TARGET_GRID_OFFSET_X, GRID_OFFSET_Y,
            hide_ships=True,
            title="Enemy Waters"
        )

        # Restore hover for target grid
        self._grid_view._hover_coord = target_hover

    def tick(self) -> float:
        """Advance frame and return delta time.

        Returns:
            Delta time in seconds
        """
        return self._clock.tick(FPS) / 1000.0

    def cleanup(self):
        """Clean up resources."""
        self._sound_manager.cleanup()
        self._font_manager.cleanup()
        pygame.quit()
