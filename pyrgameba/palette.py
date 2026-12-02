"""A few useful colors expressed in the packed 3-bit-per-channel format."""

from __future__ import annotations

from collections.abc import Mapping, Iterator
from types import MappingProxyType

from .color import Color
from .conversion import pack_channels

BLACK = Color(pack_channels(0, 0, 0))
WHITE = Color(pack_channels(7, 7, 7))
PURPLE = Color(pack_channels(7, 0, 7))
TRANSPARENT = Color(pack_channels(0, 0, 0, 0))


class Palette(Mapping[str, Color]):
    """Read-only, case-insensitive named color mapping."""

    def __init__(self, colors: Mapping[str, Color] | None = None):
        self._colors = MappingProxyType(dict(colors or {
            "black": BLACK,
            "white": WHITE,
            "purple": PURPLE,
            "transparent": TRANSPARENT,
        }))

    def __getitem__(self, key: str) -> Color:
        return self._colors[key.lower()]

    def __iter__(self) -> Iterator[str]:
        return iter(self._colors)

    def __len__(self) -> int:
        return len(self._colors)


PALETTE = Palette()
