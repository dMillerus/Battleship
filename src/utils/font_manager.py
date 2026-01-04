"""Font manager for Battleship."""

import os
from typing import Dict, Optional, Tuple

try:
    import pygame
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False


class FontManager:
    """Manages game fonts."""

    def __init__(self, assets_path: str = None):
        """Initialize font manager.

        Args:
            assets_path: Path to assets/fonts directory
        """
        self._initialized = False
        self._fonts: Dict[Tuple[str, int], any] = {}
        self._default_font_name = None

        if assets_path is None:
            base = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            assets_path = os.path.join(base, "assets", "fonts")

        self._assets_path = assets_path
        self._font_paths = {
            'regular': os.path.join(assets_path, 'Roboto-Regular.ttf'),
            'bold': os.path.join(assets_path, 'Roboto-Bold.ttf')
        }

        if PYGAME_AVAILABLE:
            pygame.font.init()
            self._initialized = True
            self._detect_available_fonts()

    def _detect_available_fonts(self):
        """Detect which fonts are available."""
        # Check for bundled Roboto
        if os.path.exists(self._font_paths['regular']):
            self._default_font_name = 'regular'
        elif os.path.exists(self._font_paths['bold']):
            self._default_font_name = 'bold'
        else:
            # Fall back to system fonts
            self._default_font_name = None

    def get_font(self, size: int, bold: bool = False) -> any:
        """Get a font at the specified size.

        Args:
            size: Font size in points
            bold: Whether to use bold variant

        Returns:
            pygame.font.Font object
        """
        if not self._initialized:
            return None

        style = 'bold' if bold else 'regular'
        cache_key = (style, size)

        if cache_key in self._fonts:
            return self._fonts[cache_key]

        font = self._load_font(size, bold)
        self._fonts[cache_key] = font
        return font

    def _load_font(self, size: int, bold: bool = False) -> any:
        """Load a font at the specified size.

        Args:
            size: Font size
            bold: Use bold variant

        Returns:
            Loaded font
        """
        if not self._initialized:
            return None

        style = 'bold' if bold else 'regular'

        # Try bundled font first
        font_path = self._font_paths.get(style)
        if font_path and os.path.exists(font_path):
            try:
                return pygame.font.Font(font_path, size)
            except Exception:
                pass

        # Fall back to system font
        try:
            # Try common system fonts
            system_fonts = ['roboto', 'arial', 'helvetica', 'sans-serif']
            for font_name in system_fonts:
                try:
                    return pygame.font.SysFont(font_name, size, bold=bold)
                except Exception:
                    continue

            # Ultimate fallback - pygame default
            return pygame.font.Font(None, size)

        except Exception:
            return pygame.font.Font(None, size)

    def render_text(self, text: str, size: int, color: Tuple[int, int, int],
                    bold: bool = False, antialias: bool = True) -> any:
        """Render text to a surface.

        Args:
            text: Text to render
            size: Font size
            color: RGB color tuple
            bold: Use bold font
            antialias: Use antialiasing

        Returns:
            pygame.Surface with rendered text
        """
        font = self.get_font(size, bold)
        if font:
            return font.render(text, antialias, color)
        return None

    def get_text_size(self, text: str, size: int, bold: bool = False) -> Tuple[int, int]:
        """Get the size of rendered text.

        Args:
            text: Text to measure
            size: Font size
            bold: Use bold font

        Returns:
            Tuple of (width, height)
        """
        font = self.get_font(size, bold)
        if font:
            return font.size(text)
        return (0, 0)

    def cleanup(self):
        """Clean up font resources."""
        self._fonts.clear()
