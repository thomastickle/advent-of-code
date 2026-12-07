"""Tests for Advent of Code 2026, day 5."""

import unittest

from advent_of_code.testing import full_input_tests, pending
from advent_of_code.year2026.day05 import part1, part2

EXAMPLE_BUTTONS = "[9] [*9] [/2] [1->9] [oct] [bksp]"


class ExampleTests(unittest.TestCase):
    """Check the published Day 5 examples."""

    @pending
    def test_part1_sum_of_numbers_reachable_in_three_presses(self):
        """Check the sum of distinct numbers reachable with the example buttons."""
        self.assertEqual(part1(EXAMPLE_BUTTONS), 4268)


FullInputTests = full_input_tests(2026, 5, part1, part2)
