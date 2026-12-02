"""Tests for Advent of Code 2026, day 2."""

import unittest

from advent_of_code.testing import answer, full_input_tests, pending
from advent_of_code.year2026.day02.day02 import solve


class ExampleTests(unittest.TestCase):
    """Check the published Day 2 examples."""

    @pending
    def test_part1_obbvb(self):
        """Check the example with repeated blue waypoints."""
        self.assertEqual(answer(solve("obbvb"), 1), 16)

    @pending
    def test_part1_roygbv(self):
        """Check the example that follows the color sequence."""
        self.assertEqual(answer(solve("roygbv"), 1), 11)

    @pending
    def test_part1_vbgyor(self):
        """Check the example with the reverse color sequence."""
        self.assertEqual(answer(solve("vbgyor"), 1), 30)

    @pending
    def test_part1_vvvvvv(self):
        """Check the example with repeated violet waypoints."""
        self.assertEqual(answer(solve("vvvvvv"), 1), 35)

    @pending
    def test_part2_rybryb(self):
        """Check the worked rearrangement example."""
        self.assertEqual(answer(solve("rybryb"), 2), 32)

    @pending
    def test_part2_vrvbvg(self):
        """Check the example with repeated violet instructions."""
        self.assertEqual(answer(solve("vrvbvg"), 2), 33)

    @pending
    def test_part2_groovyyoyo(self):
        """Check the example with repeated orange and yellow instructions."""
        self.assertEqual(answer(solve("groovyyoyo"), 2), 55)

    @pending
    def test_part2_roygbvroygbvroygbv(self):
        """Check the example with three complete color sequences."""
        self.assertEqual(answer(solve("roygbvroygbvroygbv"), 2), 103)


FullInputTests = full_input_tests(2026, 2, solve)
