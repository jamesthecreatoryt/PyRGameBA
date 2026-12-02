import unittest

import pyrgameba
from pyrgameba.conversion import channels_from_packed, expand_channel, pack_channels


class ConversionTests(unittest.TestCase):
    def test_known_literal_value_and_tuple(self):
        packed = (7 << 9) | (0 << 6) | (7 << 3) | 7
        self.assertEqual(packed, 3647)
        self.assertEqual(pyrgameba.color(packed), (255, 0, 255, 255))
        self.assertEqual(channels_from_packed(packed), (7, 0, 7, 7))

    def test_all_channel_expansions(self):
        self.assertEqual([expand_channel(i) for i in range(8)],
                         [0, 36, 73, 109, 146, 182, 219, 255])

    def test_pack_round_trip(self):
        for rgba in ((0, 0, 0, 0), (1, 2, 3, 4), (7, 7, 7, 7)):
            packed = pack_channels(*rgba)
            self.assertEqual(channels_from_packed(packed), rgba)

    def test_validation(self):
        for invalid in (-1, 4096):
            with self.subTest(value=invalid), self.assertRaises(ValueError):
                pyrgameba.color(invalid)
        for invalid in (1.5, "3647", None):
            with self.subTest(value=invalid), self.assertRaises(TypeError):
                pyrgameba.color(invalid)
        with self.assertRaises(ValueError):
            pack_channels(0, 0, 8)

    def test_bool_is_accepted_as_integer(self):
        self.assertEqual(pyrgameba.color(True), (0, 0, 0, 36))


if __name__ == "__main__":
    unittest.main()
