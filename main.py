#!/usr/bin/env python3
"""Battleship Game - Main Entry Point.

A complete, playable Battleship game with:
- Single player vs AI (Easy/Normal/Hard difficulty)
- Two player local multiplayer
- Ship placement phase with rotation
- Turn-based combat
- Sound effects
- Menu system

Controls:
- Mouse: Select and interact
- Left Click: Place ship / Fire at coordinate
- Right Click / R: Rotate ship during placement
- A: Auto-place ships
- ESC: Pause menu
- Enter: Confirm / New game after game over

Run with: python main.py
"""

import sys
import os

# Add src to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.views.renderer import Renderer
from src.controllers.game_controller import GameController


def main():
    """Main game entry point."""
    print("Starting Battleship...")
    print("Controls:")
    print("  - Left Click: Select/Place/Fire")
    print("  - Right Click or R: Rotate ship")
    print("  - A: Auto-place ships")
    print("  - ESC: Pause menu")
    print()

    # Initialize renderer
    renderer = Renderer()

    # Initialize game controller
    game_controller = GameController()

    # Connect controller to renderer
    renderer.set_game_controller(game_controller)

    # Setup main menu
    renderer.setup_main_menu()

    # Main game loop
    try:
        while renderer.running:
            # Handle input events
            renderer.handle_events()

            # Get delta time
            dt = renderer.tick()

            # Update game state
            renderer.update(dt)

            # Render frame
            renderer.render()

    except KeyboardInterrupt:
        print("\nGame interrupted.")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # Cleanup
        renderer.cleanup()
        print("Thanks for playing!")


if __name__ == "__main__":
    main()
