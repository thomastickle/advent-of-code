"""Tests for Advent of Code 2026, day 7."""

import unittest

from advent_of_code.testing import full_input_tests
from advent_of_code.year2026.day07 import (
    Combination,
    Point,
    construct_equation,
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

    def test_absolute_location(self):
        """A location given directly: A - (10606, 13707) = 0."""
        equation = construct_equation("A is at 10606,13707")
        self.assertEqual(Combination({"A": 1}, Point(-10606, -13707)), equation)

    def test_relative_location(self):
        """A relative location: A + (17, -161) - B = 0."""
        equation = construct_equation("B is +17,-161 from A")
        self.assertEqual(Combination({"A": 1, "B": -1}, Point(17, -161)), equation)

    def test_between_location(self):
        """A midpoint: E + B - 2D = 0."""
        equation = construct_equation("D is between E and B")
        expected = Combination({"E": 1, "B": 1, "D": -2}, Point(0, 0))
        self.assertEqual(expected, equation)

    def test_location_tied_only_to_another_unknown(self):
        """G and H only fix each other, so G has no single location."""
        with self.assertRaises(ValueError):
            part2(EXAMPLE_INPUT, solve_for="G")

    def test_unrecognized_instruction(self):
        """A line in no known form is rejected."""
        with self.assertRaises(ValueError):
            construct_equation("A is near B")

    def test_one_equation_per_instruction(self):
        """The example's eight lines give eight equations."""
        self.assertEqual(8, len(construct_equations(EXAMPLE_INPUT)))

    def test_part1_shovel_coordinates(self):
        """Check the shovel's coordinates in the example."""
        self.assertEqual("10185,13797", part1(EXAMPLE_INPUT))

    def test_part2_x_coordinates(self):
        """Check the coordinates of X using the example's location chain."""
        # Derived from the part 1 example by renaming SHOVEL to X.
        puzzle_input = EXAMPLE_INPUT.replace("SHOVEL is between", "X is between")
        self.assertEqual("10185,13797", part2(puzzle_input))

    def test_part2_can_find_shovel_in_published_example(self):
        """Check the configurable target against the unmodified example."""
        self.assertEqual("10185,13797", part2(EXAMPLE_INPUT, solve_for="SHOVEL"))


FullInputTests = full_input_tests(2026, 7, part1, part2)
