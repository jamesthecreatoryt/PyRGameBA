"""Optional helpers for drawing PyRGameBA colors with Pygame.

Importing this module does not require Pygame. Pygame is loaded when a helper
is called, so the conversion package remains usable without that dependency.
"""

from __future__ import annotations

from .conversion import to_rgba


def _pygame():
    try:
        import pygame
    except ImportError as exc:
        raise ImportError(
            "Pygame helpers require Pygame; install it with `pip install pygame`"
        ) from exc
    return pygame


def surface(size, *, alpha: bool = True, flags: int = 0, depth: int = 0):
    """Create a Pygame surface configured for RGBA colors by default."""
    pygame = _pygame()
    if alpha:
        flags |= pygame.SRCALPHA
        if depth == 0:
            depth = 32
    return pygame.Surface(size, flags, depth)


def fill(target, packed: object, rect=None):
    """Fill a Pygame surface with a packed color and return its dirty rect."""
    rgba = to_rgba(packed)
    return target.fill(rgba, rect) if rect is not None else target.fill(rgba)


def draw_rect(target, packed: object, rect, width: int = 0, border_radius: int = 0):
    """Draw a rectangle using a packed color and return the changed rect."""
    pygame = _pygame()
    return pygame.draw.rect(target, to_rgba(packed), rect, width, border_radius)


def draw_circle(target, packed: object, center, radius: int, width: int = 0):
    """Draw a circle using a packed color and return the changed rect."""
    pygame = _pygame()
    return pygame.draw.circle(target, to_rgba(packed), center, radius, width)


def draw_line(target, packed: object, start_pos, end_pos, width: int = 1):
    """Draw a line using a packed color and return its bounding rect."""
    pygame = _pygame()
    return pygame.draw.line(target, to_rgba(packed), start_pos, end_pos, width)
