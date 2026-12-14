"""Tests for Advent of Code 2026, day 8."""

import unittest

from advent_of_code.testing import full_input_tests, pending
from advent_of_code.year2026.day08 import (
    part1,
    part2,
    parse_input,
    char_at,
)

EXAMPLE_INPUT = """\
Seed: abcde\n
Password start: 60\n
Password length: 8\n
"""
EXAMPLE_STREAM = (
    "abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeacc"
)


class ExampleTests(unittest.TestCase):
    """Check the published Day 8 example."""

    def test_parse_input(self):
        """Check the seed and password parameters from the example."""
        inputs = parse_input(EXAMPLE_INPUT)
        self.assertEqual("abcde", inputs["seed"])
        self.assertEqual(60, inputs["password_start"])
        self.assertEqual(8, inputs["password_length"])

    def test_part1_password(self):
        """Check the password generated from the example seed and parameters."""
        self.assertEqual("dceacbed", part1(EXAMPLE_INPUT))

    def test_char_at(self):
        """Check each zero-based position in the published example stream."""
        for position, expected in enumerate(EXAMPLE_STREAM):
            with self.subTest(position=position):
                self.assertEqual(expected, char_at("abcde", position))

    @pending
    def test_part2_password(self):
        """Check the password using the part 2 start offset."""
        self.assertEqual("edebcaac", part2(EXAMPLE_INPUT))


FullInputTests = full_input_tests(2026, 8, part1, part2)
