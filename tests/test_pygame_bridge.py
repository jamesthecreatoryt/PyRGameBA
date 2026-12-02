import unittest


class PygameBridgeTests(unittest.TestCase):
    def test_bridge_import_is_optional(self):
        from pyrgameba.pygame_bridge import fill
        self.assertTrue(callable(fill))

    def test_surface_fill_and_draw_when_available(self):
        try:
            import pygame
        except ImportError:
            self.skipTest("Pygame is not installed in this interpreter")
        from pyrgameba.pygame_bridge import draw_circle, fill, surface

        target = surface((16, 16))
        fill(target, 4095)
        self.assertEqual(target.get_at((0, 0)), pygame.Color(255, 255, 255, 255))
        draw_circle(target, 3647, (8, 8), 3)
        self.assertEqual(target.get_at((8, 8)), pygame.Color(255, 0, 255, 255))


if __name__ == "__main__":
    unittest.main()
