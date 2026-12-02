"""16-bit RRR GGG BBB AAA 0000 framebuffer and SDL presentation adapter."""

from __future__ import annotations

from array import array
from operator import index

from .conversion import (
    MAX_PACKED,
    build_lookup_tables,
    from_storage16,
    pack_channels,
    to_rgba,
    to_storage16,
    validate_packed,
)

_STORAGE_LUT: tuple[int, ...] | None = None
_RGBA_LUT: tuple[tuple[int, int, int, int], ...] | None = None
_QUANTIZE_LUT = tuple(round(value * 7 / 255) for value in range(256))


def init_tables() -> None:
    """Prepare lookup data for every one of the 4096 colors."""
    global _STORAGE_LUT, _RGBA_LUT
    if _STORAGE_LUT is None:
        _STORAGE_LUT, _RGBA_LUT = build_lookup_tables()


def storage_lookup() -> tuple[int, ...]:
    init_tables()
    assert _STORAGE_LUT is not None
    return _STORAGE_LUT


def rgba_lookup():
    init_tables()
    assert _RGBA_LUT is not None
    return _RGBA_LUT


def _quantize_channel(value: int) -> int:
    return min(7, max(0, round(value * 7 / 255)))


def _coerce_pixel(value) -> int:
    """Accept packed 12-bit ints, 16-bit storage words, or RGBA sequences."""
    if isinstance(value, int):
        if 0 <= value <= MAX_PACKED:
            return value
        if 0 <= value <= 0xFFFF:
            return from_storage16(value)
        raise ValueError("integer color must be a packed 12-bit or storage 16-bit value")
    try:
        channels = tuple(value)
    except TypeError:
        raise TypeError("color must be an integer or an RGBA sequence") from None
    if len(channels) not in (3, 4):
        raise ValueError("RGBA sequences must contain 3 or 4 channels")
    if len(channels) == 3:
        channels += (255,)
    vals = []
    for ch in channels:
        try:
            ch = index(ch)
        except TypeError:
            raise TypeError("RGBA channels must be integers") from None
        if not 0 <= ch <= 255:
            raise ValueError("8-bit RGBA channels must be between 0 and 255")
        vals.append(_quantize_channel(ch))
    return pack_channels(*vals)


class Surface16:
    """A compact 16-bit software surface using RRR GGG BBB AAA 0000 words."""

    __slots__ = ("width", "height", "_pixels", "_pygame_surface",
                 "_render_surface", "_pygame", "_storage_dirty", "_dirty")

    def __init__(self, size, *, backing_surface=None, pygame_module=None):
        width, height = size
        if not isinstance(width, int) or not isinstance(height, int):
            raise TypeError("surface dimensions must be integers")
        if width <= 0 or height <= 0:
            raise ValueError("surface dimensions must be positive")
        if pygame_module is None:
            active_display = globals().get("display")
            pygame_module = getattr(active_display, "_pygame", None)
        self.width, self.height = width, height
        self._pixels = array("H", [0]) * (width * height)
        self._pygame_surface = backing_surface
        self._pygame = pygame_module
        self._render_surface = (
            pygame_module.Surface(size, pygame_module.SRCALPHA, 32)
            if pygame_module is not None else None
        )
        self._storage_dirty = False
        self._dirty = True

    @property
    def size(self):
        return self.width, self.height

    def get_size(self):
        return self.size

    def fill(self, color, rect=None):
        packed = _coerce_pixel(color)
        word = storage_lookup()[packed]
        x, y, width, height = _clip_rect(rect, self.width, self.height)
        if self._storage_dirty and (x != 0 or y != 0 or width != self.width or height != self.height):
            self._sync_storage()
        if x == 0 and y == 0 and width == self.width and height == self.height:
            self._pixels[:] = array("H", [word]) * (width * height)
        else:
            row = array("H", [word]) * width
            for yy in range(y, y + height):
                start = yy * self.width + x
                self._pixels[start:start + width] = row
        if self._render_surface is not None:
            rgba = rgba_lookup()[packed]
            target_rect = (x, y, width, height)
            self._render_surface.fill(rgba, target_rect)
        self._storage_dirty = False
        self._dirty = True
        return (x, y, width, height)

    def set_at(self, pos, color):
        x, y = pos
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise IndexError("pixel coordinate outside surface")
        if self._storage_dirty:
            self._sync_storage()
        packed = _coerce_pixel(color)
        self._pixels[y * self.width + x] = storage_lookup()[packed]
        if self._render_surface is not None:
            self._render_surface.set_at((x, y), rgba_lookup()[packed])
        self._dirty = True

    def get_at(self, pos):
        x, y = pos
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise IndexError("pixel coordinate outside surface")
        if self._render_surface is not None:
            return tuple(self._render_surface.get_at((x, y)))
        word = self._pixels[y * self.width + x]
        return rgba_lookup()[from_storage16(word)]

    def get_storage_at(self, pos):
        x, y = pos
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise IndexError("pixel coordinate outside surface")
        if self._storage_dirty:
            self._sync_storage()
        return self._pixels[y * self.width + x]

    def get_buffer(self):
        """Return a read-only bytes snapshot of the 16-bit framebuffer."""
        if self._storage_dirty:
            self._sync_storage()
        return self._pixels.tobytes()

    def _present(self, pygame):
        if self._pygame_surface is None or not self._dirty:
            return
        if self._render_surface is not None:
            self._pygame_surface.blit(self._render_surface, (0, 0))
        else:
            rgba_bytes = bytearray(self.width * self.height * 4)
            lut = rgba_lookup()
            for i, word in enumerate(self._pixels):
                rgba_bytes[i * 4:i * 4 + 4] = bytes(lut[from_storage16(word)])
            frame = pygame.image.frombuffer(rgba_bytes, self.size, "RGBA")
            self._pygame_surface.blit(frame, (0, 0))
        self._dirty = False

    def _sync_storage(self):
        """Quantize the SDL render image back into the exact 16-bit words."""
        if not self._storage_dirty or self._render_surface is None:
            return
        data = self._pygame.image.tobytes(self._render_surface, "RGBA")
        quantize = _QUANTIZE_LUT
        out = self._pixels
        for pixel, offset in enumerate(range(0, len(data), 4)):
            r, g, b, a = data[offset:offset + 4]
            packed = ((quantize[r] << 9) | (quantize[g] << 6) |
                      (quantize[b] << 3) | quantize[a])
            out[pixel] = packed << 4
        self._storage_dirty = False

    def blit(self, source, dest, area=None):
        """Blit another PyRGameBA surface using SDL's fast surface path."""
        if self._render_surface is not None and isinstance(source, Surface16):
            if source._render_surface is not None:
                result = self._render_surface.blit(source._render_surface, dest, area)
                self._storage_dirty = True
                self._dirty = True
                return result
        raise TypeError("blit source must be a PyRGameBA surface with SDL rendering enabled")


def _clip_rect(rect, width, height):
    if rect is None:
        return 0, 0, width, height
    if hasattr(rect, "x"):
        x, y, w, h = rect.x, rect.y, rect.width, rect.height
    else:
        x, y, w, h = rect
    x0, y0 = max(0, int(x)), max(0, int(y))
    x1, y1 = min(width, int(x + w)), min(height, int(y + h))
    return x0, y0, max(0, x1 - x0), max(0, y1 - y0)


class _Display:
    def __init__(self):
        self._pygame = None
        self._screen = None

    def _load(self):
        try:
            import pygame
        except ImportError as exc:
            raise ImportError("PyRGameBA display requires Pygame-ce") from exc
        self._pygame = pygame
        return pygame

    def set_mode(self, size, flags=0, depth=0, **kwargs):
        pygame = self._load()
        if not pygame.get_init():
            pygame.init()
        backing = pygame.display.set_mode(size, flags, depth, **kwargs)
        self._screen = Surface16(size, backing_surface=backing, pygame_module=pygame)
        self._screen.fill(0)
        return self._screen

    def update(self, *args):
        pygame = self._load()
        if self._screen is not None:
            self._screen._present(pygame)
        return pygame.display.update(*args)

    def flip(self):
        pygame = self._load()
        if self._screen is not None:
            self._screen._present(pygame)
        return pygame.display.flip()

    def __getattr__(self, name):
        return getattr(self._load().display, name)


class _Draw:
    """Small drawing subset that writes directly into 16-bit storage."""

    @staticmethod
    def rect(surface, color, rect, width=0, border_radius=0):
        if surface._render_surface is not None:
            packed = _coerce_pixel(color)
            result = surface._pygame.draw.rect(
                surface._render_surface, rgba_lookup()[packed], rect,
                width, border_radius,
            )
            surface._storage_dirty = surface._dirty = True
            return result
        x, y, w, h = rect
        packed = _coerce_pixel(color)
        word = storage_lookup()[packed]
        x0, y0, w0, h0 = _clip_rect((x, y, w, h), surface.width, surface.height)
        if width <= 0:
            return surface.fill(packed, (x0, y0, w0, h0))
        for yy in range(y0, y0 + h0):
            for xx in range(x0, x0 + w0):
                if (xx - x0 < width or yy - y0 < width or
                        x0 + w0 - xx <= width or y0 + h0 - yy <= width):
                    surface._pixels[yy * surface.width + xx] = word
        surface._dirty = True
        return (x0, y0, w0, h0)

    @staticmethod
    def circle(surface, color, center, radius, width=0):
        if surface._render_surface is not None:
            packed = _coerce_pixel(color)
            result = surface._pygame.draw.circle(
                surface._render_surface, rgba_lookup()[packed], center, radius, width
            )
            surface._storage_dirty = surface._dirty = True
            return result
        cx, cy = center
        packed = _coerce_pixel(color)
        word = storage_lookup()[packed]
        radius = int(radius)
        inner = max(0, radius - int(width))
        for y in range(max(0, cy - radius), min(surface.height, cy + radius + 1)):
            for x in range(max(0, cx - radius), min(surface.width, cx + radius + 1)):
                distance = (x - cx) ** 2 + (y - cy) ** 2
                if inner * inner <= distance <= radius * radius:
                    surface._pixels[y * surface.width + x] = word
        surface._dirty = True
        return (max(0, cx-radius), max(0, cy-radius),
                min(surface.width, cx+radius+1)-max(0,cx-radius),
                min(surface.height, cy+radius+1)-max(0,cy-radius))


display = _Display()
draw = _Draw()


def init():
    """Initialize Pygame and precompute storage and presentation tables."""
    init_tables()
    pygame = display._load()
    return pygame.init()


def quit():
    """Quit Pygame if it has been loaded."""
    if display._pygame is not None:
        display._pygame.quit()
