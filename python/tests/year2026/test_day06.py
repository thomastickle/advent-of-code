"""Tests for Advent of Code 2026, day 6."""

import unittest

from advent_of_code.testing import full_input_tests, pending
from advent_of_code.year2026.day06 import (
    construct_graph,
    find_corners,
    find_distance_from_corner,
    find_light_coordinates,
    part1,
    part2,
)


EXAMPLE_INPUT = """\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""


class ExampleTests(unittest.TestCase):
    """Check the published Day 6 examples."""
    EXPECTED = {
        1: {3, 4, 6},
        2: {5, 9},
        3: {1, 8},
        4: {1, 9},
        5: {2, 6, 7},
        6: {1, 5, 8, 9},
        7: {5, 8},
        8: {3, 6, 7},
        9: {2, 4, 6},
    }

    def test_construct_graph(self):
        """Check the example's connections in both directions."""
        self.assertEqual(construct_graph(EXAMPLE_INPUT), self.EXPECTED)

    def test_find_corners(self):
        """Check the corner IDs in the example grid, regardless of order."""
        self.assertCountEqual(find_corners(construct_graph(EXAMPLE_INPUT)), [2, 3, 4, 7])

    def test_find_distance_from_corner(self):
        """Check shortest distances from a corner of the example grid."""
        # Distances are derived from the grid shown in the example.
        expected = {4: 0, 1: 1, 9: 1, 2: 2, 3: 2, 6: 2, 5: 3, 8: 3, 7: 4}
        self.assertEqual(find_distance_from_corner(construct_graph(EXAMPLE_INPUT), 4), expected)

    def test_part1_middle_light(self):
        """Check the ID of the middle light in the example grid."""
        self.assertEqual(part1(EXAMPLE_INPUT), 6)

    def test_part2_oriented_coordinates(self):
        """Check the example's target coordinates after orienting the grid."""
        reference_positions = {1: (11, 20), 2: (10, 22), 3: (12, 20)}
        self.assertEqual(find_light_coordinates(construct_graph(EXAMPLE_INPUT), reference_positions, 7), "12,22")

    def test_part2_ambiguous_reference(self):
        """Reject an orientation when the known references do not locate the target."""
        # One reference is taken from the example; omitting the others is a derived case.
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            find_light_coordinates(construct_graph(EXAMPLE_INPUT), {1: (11, 20)}, 7)


FullInputTests = full_input_tests(2026, 6, part1, part2)
