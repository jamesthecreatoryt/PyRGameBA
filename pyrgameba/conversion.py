"""Packing and conversion helpers for 3-bit RGBA channels."""

from __future__ import annotations

from operator import index

MAX_PACKED = (1 << 12) - 1
STORAGE_SHIFT = 4
STORAGE_MASK = 0xFFF0


def _channel(value: object, name: str) -> int:
    try:
        result = index(value)
    except TypeError:
        raise TypeError(f"{name} channel must be an integer") from None
    if not 0 <= result <= 7:
        raise ValueError(f"{name} channel must be between 0 and 7")
    return result


def validate_packed(value: object) -> int:
    """Return *value* as an int after checking it is an unsigned 12-bit value."""
    try:
        result = index(value)
    except TypeError:
        raise TypeError("packed RGBA value must be an integer") from None
    if not 0 <= result <= MAX_PACKED:
        raise ValueError("packed RGBA value must be between 0 and 4095")
    return result


def channels_from_packed(value: object) -> tuple[int, int, int, int]:
    """Extract red, green, blue, alpha channels (each 0..7)."""
    packed = validate_packed(value)
    return ((packed >> 9) & 7, (packed >> 6) & 7,
            (packed >> 3) & 7, packed & 7)


def expand_channel(value: object) -> int:
    """Scale one 3-bit channel to 8-bit using the requested rounding rule."""
    channel = _channel(value, "color")
    return round(channel * 255 / 7)


def to_rgba(value: object) -> tuple[int, int, int, int]:
    """Convert a packed 12-bit integer into an 8-bit ``(R, G, B, A)`` tuple."""
    return tuple(expand_channel(c) for c in channels_from_packed(value))  # type: ignore[return-value]


def to_storage16(value: object) -> int:
    """Encode packed RGBA into RRR GGG BBB AAA 0000 16-bit storage."""
    return validate_packed(value) << STORAGE_SHIFT


def from_storage16(value: object) -> int:
    """Decode a 16-bit storage word to the unchanged CPython 12-bit value."""
    try:
        word = index(value)
    except TypeError:
        raise TypeError("storage pixel must be an integer") from None
    if not 0 <= word <= 0xFFFF:
        raise ValueError("storage pixel must be between 0 and 65535")
    if word & 0xF:
        raise ValueError("the low four storage bits must be zero")
    return word >> STORAGE_SHIFT


def build_lookup_tables():
    """Build immutable 4096-entry storage and RGBA lookup tables."""
    storage = tuple(value << STORAGE_SHIFT for value in range(MAX_PACKED + 1))
    rgba = tuple(to_rgba(value) for value in range(MAX_PACKED + 1))
    return storage, rgba


def from_packed(value: object) -> tuple[int, int, int, int]:
    """Alias for :func:`to_rgba`."""
    return to_rgba(value)


def pack_channels(red: object, green: object, blue: object,
                  alpha: object = 7) -> int:
    """Pack four 3-bit channels in CPython literal order into a 12-bit integer."""
    r = _channel(red, "red")
    g = _channel(green, "green")
    b = _channel(blue, "blue")
    a = _channel(alpha, "alpha")
    return (r << 9) | (g << 6) | (b << 3) | a
