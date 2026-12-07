"""Tests for Advent of Code 2026, day 4."""

import unittest

from advent_of_code.testing import full_input_tests, pending
from advent_of_code.year2026.day04.day04 import part1, part2


PART2_EXAMPLE = """\
rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r"""


class ExampleTests(unittest.TestCase):
    """Check the published Day 4 examples."""

    @pending
    def test_part1_repeating_colors(self):
        """Check a barcode with a repeating three-color pattern."""
        self.assertEqual(part1("rgbrgbrgbr"), 3)

    @pending
    def test_part1_unknown_first_color(self):
        """Check a barcode with an unknown first color."""
        self.assertEqual(part1("?rv"), 2)

    @pending
    def test_part1_five_instructions(self):
        """Check the example requiring five instructions."""
        self.assertEqual(part1("o??v???y"), 5)

    @pending
    def test_part1_four_instructions(self):
        """Check the example requiring four instructions."""
        self.assertEqual(part1("??bg?v??"), 4)

    @pending
    def test_part1_one_known_color(self):
        """Check a barcode with only one known color."""
        self.assertEqual(part1("??b?????"), 1)

    @pending
    def test_part1_all_unknown(self):
        """Check a barcode with no known colors."""
        self.assertEqual(part1("???"), 1)

    @pending
    def test_part1_all_barcodes(self):
        """Check the total for all six example barcodes."""
        puzzle_input = "rgbrgbrgbr\n?rv\no??v???y\n??bg?v??\n??b?????\n???"
        self.assertEqual(part1(puzzle_input), 16)

    @pending
    def test_part2_document_as_one_barcode(self):
        """Check the example document read as a single barcode."""
        self.assertEqual(part2(PART2_EXAMPLE), 16)


FullInputTests = full_input_tests(2026, 4, part1, part2)
