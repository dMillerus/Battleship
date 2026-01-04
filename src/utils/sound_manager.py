"""Sound manager for Battleship."""

import os
from typing import Dict, Optional

try:
    import pygame
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False


class SoundManager:
    """Manages game sound effects and music."""

    # Sound event names
    MENU_SELECT = "menu_select"
    SHIP_PLACED = "place"
    HIT = "hit"
    MISS = "miss"
    SUNK = "sunk"
    VICTORY = "victory"
    DEFEAT = "defeat"
    ERROR = "error"

    def __init__(self, assets_path: str = None):
        """Initialize sound manager.

        Args:
            assets_path: Path to assets directory
        """
        self._initialized = False
        self._enabled = True
        self._volume = 0.7
        self._sounds: Dict[str, any] = {}

        if assets_path is None:
            # Default to assets/sounds relative to project root
            base = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            assets_path = os.path.join(base, "assets", "sounds")

        self._assets_path = assets_path

        if PYGAME_AVAILABLE:
            self._init_pygame_audio()

    def _init_pygame_audio(self):
        """Initialize pygame audio system."""
        try:
            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
            self._initialized = True
            self._load_sounds()
        except Exception as e:
            print(f"Warning: Could not initialize audio: {e}")
            self._initialized = False

    def _load_sounds(self):
        """Load all sound files."""
        if not self._initialized:
            return

        sound_files = {
            self.MENU_SELECT: "menu_select.wav",
            self.SHIP_PLACED: "place.wav",
            self.HIT: "hit.wav",
            self.MISS: "miss.wav",
            self.SUNK: "sunk.wav",
            self.VICTORY: "victory.wav",
            self.DEFEAT: "defeat.wav",
            self.ERROR: "error.wav"
        }

        for name, filename in sound_files.items():
            path = os.path.join(self._assets_path, filename)
            if os.path.exists(path):
                try:
                    self._sounds[name] = pygame.mixer.Sound(path)
                    self._sounds[name].set_volume(self._volume)
                except Exception as e:
                    print(f"Warning: Could not load sound {filename}: {e}")
            else:
                # Generate placeholder sound if file not found
                self._sounds[name] = self._generate_placeholder_sound(name)

    def _generate_placeholder_sound(self, sound_type: str) -> Optional[any]:
        """Generate a simple placeholder sound.

        Args:
            sound_type: Type of sound to generate

        Returns:
            pygame.mixer.Sound or None
        """
        if not self._initialized:
            return None

        try:
            import array
            import math

            sample_rate = 44100
            duration = 0.1  # 100ms

            # Different tones for different sound types
            frequencies = {
                self.MENU_SELECT: 800,
                self.SHIP_PLACED: 400,
                self.HIT: 200,
                self.MISS: 300,
                self.SUNK: 150,
                self.VICTORY: 600,
                self.DEFEAT: 100,
                self.ERROR: 250
            }

            freq = frequencies.get(sound_type, 440)
            n_samples = int(sample_rate * duration)

            # Generate sine wave
            samples = array.array('h')
            for i in range(n_samples):
                t = i / sample_rate
                # Apply envelope for smooth start/end
                envelope = min(1.0, i / 1000) * min(1.0, (n_samples - i) / 1000)
                value = int(32767 * envelope * math.sin(2 * math.pi * freq * t))
                samples.append(value)
                samples.append(value)  # Stereo

            sound = pygame.mixer.Sound(buffer=samples)
            sound.set_volume(self._volume * 0.3)  # Quieter for generated sounds
            return sound

        except Exception:
            return None

    def play(self, sound_name: str):
        """Play a sound effect.

        Args:
            sound_name: Name of the sound to play
        """
        if not self._enabled or not self._initialized:
            return

        sound = self._sounds.get(sound_name)
        if sound:
            try:
                sound.play()
            except Exception:
                pass

    def set_volume(self, volume: float):
        """Set master volume.

        Args:
            volume: Volume level (0.0 to 1.0)
        """
        self._volume = max(0.0, min(1.0, volume))
        for sound in self._sounds.values():
            if sound:
                try:
                    sound.set_volume(self._volume)
                except Exception:
                    pass

    def set_enabled(self, enabled: bool):
        """Enable or disable sound.

        Args:
            enabled: True to enable sounds
        """
        self._enabled = enabled

    def toggle_enabled(self) -> bool:
        """Toggle sound on/off.

        Returns:
            New enabled state
        """
        self._enabled = not self._enabled
        return self._enabled

    @property
    def is_enabled(self) -> bool:
        """Check if sound is enabled."""
        return self._enabled

    @property
    def volume(self) -> float:
        """Get current volume level."""
        return self._volume

    def cleanup(self):
        """Clean up audio resources."""
        if self._initialized:
            try:
                pygame.mixer.quit()
            except Exception:
                pass
