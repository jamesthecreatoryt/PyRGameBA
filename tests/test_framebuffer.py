import unittest

import pyrgameba
from pyrgameba.conversion import from_storage16, to_storage16
from pyrgameba.framebuffer import Surface16, rgba_lookup, storage_lookup


class StorageTests(unittest.TestCase):
    def test_every_packed_color_round_trips_and_low_nibble_is_zero(self):
        storage = storage_lookup()
        rgba = rgba_lookup()
        self.assertEqual(len(storage), 4096)
        self.assertEqual(len(rgba), 4096)
        for packed in range(4096):
            word = to_storage16(packed)
            self.assertEqual(word, packed << 4)
            self.assertEqual(word & 0xF, 0)
            self.assertEqual(from_storage16(word), packed)
        self.assertEqual(to_storage16(0xE3F), 0xE3F0)

    def test_channel_alpha_lookup(self):
        packed = pyrgameba.pack_channels(7, 0, 7, 0)
        self.assertEqual(rgba_lookup()[packed], (255, 0, 255, 0))

    def test_surface_stores_16_bit_custom_words(self):
        screen = Surface16((3, 2))
        screen.fill(0xE3F)
        self.assertEqual(screen.get_storage_at((1, 1)), 0xE3F0)
        self.assertEqual(screen.get_at((1, 1)), (255, 0, 255, 255))
        self.assertEqual(len(screen.get_buffer()), 3 * 2 * 2)
        screen.set_at((0, 0), (255, 0, 0, 0))
        self.assertEqual(screen.get_at((0, 0)), (255, 0, 0, 0))

    def test_partial_fill_keeps_other_rows_and_columns(self):
        screen = Surface16((3, 2))
        screen.fill(0xFFF)
        screen.fill(0x000, (1, 1, 1, 1))
        self.assertEqual(screen.get_storage_at((1, 1)), 0)
        self.assertEqual(screen.get_storage_at((0, 1)), 0xFFF0)
        self.assertEqual(screen.get_storage_at((1, 0)), 0xFFF0)

    def test_init_and_pygame_display_example(self):
        try:
            import pygame
        except ImportError:
            self.skipTest("Pygame-ce is unavailable")
        import os
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        pyrgameba.init()
        screen = pyrgameba.display.set_mode((8, 8))
        screen.fill(0xE3F)
        sprite = pyrgameba.Surface16((8, 8))
        sprite.fill(0)
        pyrgameba.draw.circle(sprite, 0xFFF, (4, 4), 2)
        screen.fill(0x001)
        screen.blit(sprite, (0, 0))
        self.assertEqual(screen.get_at((4, 4)), (255, 255, 255, 255))
        self.assertEqual(screen.get_storage_at((4, 4)), 0xFFF0)
        self.assertEqual(screen.get_at((0, 0)), (0, 0, 0, 36))
        pyrgameba.display.flip()
        self.assertEqual(pygame.display.get_surface().get_at((4, 4)),
                         pygame.Color(255, 255, 255, 255))
        pyrgameba.quit()


if __name__ == "__main__":
    unittest.main()
