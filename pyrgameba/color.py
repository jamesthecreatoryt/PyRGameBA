"""Simple public color conversion API and immutable color value."""

from __future__ import annotations

from dataclasses import dataclass

from .conversion import channels_from_packed, to_rgba, validate_packed


def color(value: object) -> tuple[int, int, int, int]:
    """Convert a packed RGBA integer to an 8-bit tuple accepted by Pygame."""
    return to_rgba(value)


@dataclass(frozen=True, slots=True)
class Color:
    """A validated packed RGBA color with convenient channel access."""

    packed: int

    def __post_init__(self) -> None:
        object.__setattr__(self, "packed", validate_packed(self.packed))

    @property
    def channels(self) -> tuple[int, int, int, int]:
        return channels_from_packed(self.packed)

    @property
    def rgba(self) -> tuple[int, int, int, int]:
        return to_rgba(self.packed)

    @property
    def pygame(self) -> tuple[int, int, int, int]:
        """Return the 8-bit tuple expected by Pygame."""
        return self.rgba

    def __iter__(self):
        return iter(self.rgba)
