"""Tests for Advent of Code 2026, day 2."""

import unittest

from advent_of_code.testing import full_input_tests, pending
from advent_of_code.year2026.day02.day02 import part1, part2


class ExampleTests(unittest.TestCase):
    """Check the published Day 2 examples."""

    @pending
    def test_part1_obbvb(self):
        """Check the example with repeated blue waypoints."""
        self.assertEqual(part1("obbvb"), 16)

    @pending
    def test_part1_roygbv(self):
        """Check the example that follows the color sequence."""
        self.assertEqual(part1("roygbv"), 11)

    @pending
    def test_part1_vbgyor(self):
        """Check the example with the reverse color sequence."""
        self.assertEqual(part1("vbgyor"), 30)

    @pending
    def test_part1_vvvvvv(self):
        """Check the example with repeated violet waypoints."""
        self.assertEqual(part1("vvvvvv"), 35)

    @pending
    def test_part2_rybryb(self):
        """Check the worked rearrangement example."""
        self.assertEqual(part2("rybryb"), 32)

    @pending
    def test_part2_vrvbvg(self):
        """Check the example with repeated violet instructions."""
        self.assertEqual(part2("vrvbvg"), 33)

    @pending
    def test_part2_groovyyoyo(self):
        """Check the example with repeated orange and yellow instructions."""
        self.assertEqual(part2("groovyyoyo"), 55)

    @pending
    def test_part2_roygbvroygbvroygbv(self):
        """Check the example with three complete color sequences."""
        self.assertEqual(part2("roygbvroygbvroygbv"), 103)


FullInputTests = full_input_tests(2026, 2, part1, part2)
