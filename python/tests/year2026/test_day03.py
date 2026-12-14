"""Tests for Advent of Code 2026, day 3."""

import unittest

from advent_of_code.testing import full_input_tests, pending
from advent_of_code.year2026.day03 import part1, part2


class ExampleTests(unittest.TestCase):
    """Check the published Day 3 examples."""

    @pending
    def test_part1_one_square_large(self):
        self.assertEqual(1, part1("#...#\n.....\n.....\n.....\n#...#"))

    @pending
    def test_part1_one_square_offset(self):
        self.assertEqual(1, part1(".#..#\n.....\n.....\n.#..#"))

    @pending
    def test_part1_one_square_small(self):
        self.assertEqual(1, part1(".....\n.....\n.....\n.##..\n.##..\n....."))

    @pending
    def test_part1_one_square_extra_trees(self):
        self.assertEqual(1, part1("#.###\n.##.#\n##.##\n.#.#.\n.##.#"))

    @pending
    def test_part1_two_nested_squares(self):
        self.assertEqual(2, part1("#..#\n.##.\n.##.\n#..#"))

    @pending
    def test_part1_two_overlapping_squares(self):
        self.assertEqual(2, part1("#...#\n.....\n..#.#\n.....\n#.#.#"))

    @pending
    def test_part1_two_offset_squares(self):
        puzzle_input = "#...#..\n.......\n..#...#\n.......\n#...#..\n.......\n..#...#"
        self.assertEqual(2, part1(puzzle_input))

    @pending
    def test_part1_two_small_squares(self):
        self.assertEqual(2, part1(".##..\n.##.#\n.....\n#.##.\n..##."))

    @pending
    def test_part1_five_squares(self):
        self.assertEqual(5, part1("#.#.#\n.....\n#.#.#\n.....\n#.#.#"))

    @pending
    def test_part1_thirty_squares(self):
        self.assertEqual(30, part1("#####\n#####\n#####\n#####\n#####"))

    @pending
    def test_part2_one_square_aligned(self):
        self.assertEqual(1, part2("#...#\n.....\n.....\n.....\n#...#"))

    @pending
    def test_part2_one_square_rotated(self):
        self.assertEqual(1, part2(".#...\n....#\n.....\n#....\n...#."))

    @pending
    def test_part2_one_square_diamond(self):
        self.assertEqual(1, part2("..#..\n.....\n#...#\n.....\n..#.."))

    @pending
    def test_part2_one_square_large_rotated(self):
        puzzle_input = "....#..\n.......\n#......\n.......\n......#\n.......\n..#...."
        self.assertEqual(1, part2(puzzle_input))

    @pending
    def test_part2_six_squares_aligned(self):
        puzzle_input = "#..#..#\n.......\n.......\n#..#..#\n.......\n.......\n#..#..#"
        self.assertEqual(6, part2(puzzle_input))

    @pending
    def test_part2_six_squares_rotated(self):
        puzzle_input = "..#....\n....#..\n.#....#\n...#...\n#....#.\n..#....\n....#.."
        self.assertEqual(6, part2(puzzle_input))

    @pending
    def test_part2_five_squares(self):
        self.assertEqual(5, part2("#.###\n.##.#\n##.##\n.#.#.\n.##.#"))

    @pending
    def test_part2_196_squares(self):
        puzzle_input = "#######\n#######\n#######\n#######\n#######\n#######\n#######"
        self.assertEqual(196, part2(puzzle_input))


FullInputTests = full_input_tests(2026, 3, part1, part2)
