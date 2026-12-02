"""Convert compact 12-bit RGBA values to colors usable by Python graphics APIs."""

from .color import Color, color
from .conversion import (
    channels_from_packed,
    expand_channel,
    from_packed,
    pack_channels,
    to_rgba,
)
from .palette import Palette, PALETTE, PURPLE, TRANSPARENT, WHITE, BLACK
from .conversion import from_storage16, to_storage16
from .framebuffer import Surface16, display, draw, init, init_tables, quit


def __getattr__(name):
    """Forward other Pygame names for convenient access through this package."""
    import pygame
    return getattr(pygame, name)

__all__ = [
    "Color",
    "Surface16",
    "display",
    "draw",
    "init",
    "init_tables",
    "quit",
    "Palette",
    "PALETTE",
    "PURPLE",
    "TRANSPARENT",
    "WHITE",
    "BLACK",
    "color",
    "channels_from_packed",
    "expand_channel",
    "from_packed",
    "pack_channels",
    "to_rgba",
    "to_storage16",
    "from_storage16",
]

__version__ = "0.1.0"
