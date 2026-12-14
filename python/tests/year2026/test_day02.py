"""Tests for Advent of Code 2026, day 2."""

import unittest

from advent_of_code.testing import full_input_tests, pending
from advent_of_code.year2026.day02 import part1, part2


class ExampleTests(unittest.TestCase):
    """Check the published Day 2 examples."""

    @pending
    def test_part1_obbvb(self):
        """Check the example with repeated blue waypoints."""
        self.assertEqual(16, part1("obbvb"))

    @pending
    def test_part1_roygbv(self):
        """Check the example that follows the color sequence."""
        self.assertEqual(11, part1("roygbv"))

    @pending
    def test_part1_vbgyor(self):
        """Check the example with the reverse color sequence."""
        self.assertEqual(30, part1("vbgyor"))

    @pending
    def test_part1_vvvvvv(self):
        """Check the example with repeated violet waypoints."""
        self.assertEqual(35, part1("vvvvvv"))

    @pending
    def test_part2_rybryb(self):
        """Check the worked rearrangement example."""
        self.assertEqual(32, part2("rybryb"))

    @pending
    def test_part2_vrvbvg(self):
        """Check the example with repeated violet instructions."""
        self.assertEqual(33, part2("vrvbvg"))

    @pending
    def test_part2_groovyyoyo(self):
        """Check the example with repeated orange and yellow instructions."""
        self.assertEqual(55, part2("groovyyoyo"))

    @pending
    def test_part2_roygbvroygbvroygbv(self):
        """Check the example with three complete color sequences."""
        self.assertEqual(103, part2("roygbvroygbvroygbv"))


FullInputTests = full_input_tests(2026, 2, part1, part2)
