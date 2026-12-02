import unittest

from pyrgameba import Color, PALETTE, PURPLE


class ColorPaletteTests(unittest.TestCase):
    def test_color_object(self):
        self.assertEqual(PURPLE.packed, 3647)
        self.assertEqual(PURPLE.channels, (7, 0, 7, 7))
        self.assertEqual(PURPLE.rgba, (255, 0, 255, 255))
        self.assertEqual(tuple(PURPLE), PURPLE.rgba)

    def test_color_validates(self):
        with self.assertRaises(ValueError):
            Color(4096)

    def test_palette_is_case_insensitive(self):
        self.assertIs(PALETTE["PURPLE"], PURPLE)
        self.assertEqual(len(PALETTE), 4)


if __name__ == "__main__":
    unittest.main()
