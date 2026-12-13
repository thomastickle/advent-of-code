"""Tests for Advent of Code 2026, day 7."""

import unittest

from sympy import Symbol

from advent_of_code.testing import full_input_tests, pending
from advent_of_code.year2026.day07 import (
    construct_equations,
    part1,
    part2,
)

EXAMPLE_INPUT = """\
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""


class ExampleTests(unittest.TestCase):
    """Check the published Day 7 examples."""

    def test_construct_equations_for_absolute_location(self):
        """An absolute location alone leaves no unresolved equations."""
        self.assertEqual(construct_equations("A is at 10606,13707"), ([], []))

    def test_construct_equations_from_example(self):
        """Check all relative and midpoint equations after substituting known locations."""
        b, c, d, g, h, shovel = (Symbol(name) for name in ("B", "C", "D", "G", "H", "SHOVEL"))
        expected_x = [10623 - b, d - 91 - c, h - g, 9960 + c - 2 * shovel, 10379 + b - 2 * d]
        expected_y = [13546 - b, d + 60 - c, h - g, 13817 + c - 2 * shovel, 13888 + b - 2 * d]
        self.assertEqual(construct_equations(EXAMPLE_INPUT), (expected_x, expected_y))

    def test_part1_shovel_coordinates(self):
        """Check the shovel's coordinates in the example."""
        self.assertEqual(part1(EXAMPLE_INPUT), "10185,13797")

    def test_part2_x_coordinates(self):
        """Check the coordinates of X using the example's location chain."""
        # Derived from the part 1 example by renaming SHOVEL to X.
        puzzle_input = EXAMPLE_INPUT.replace("SHOVEL is between", "X is between")
        self.assertEqual(part2(puzzle_input), "10185,13797")

    def test_part2_can_find_shovel_in_published_example(self):
        """Check the configurable target against the unmodified example."""
        self.assertEqual(part2(EXAMPLE_INPUT, solve_for="SHOVEL"), "10185,13797")

FullInputTests = full_input_tests(2026, 7, part1, part2)
