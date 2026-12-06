"""Tests for Advent of Code 2026, day 3."""

import unittest

from advent_of_code.testing import answer, full_input_tests, pending
from advent_of_code.year2026.day03.day03 import solve


class ExampleTests(unittest.TestCase):
    """Check the published Day 3 examples."""

    @pending
    def test_part1_one_square_large(self):
        self.assertEqual(answer(solve("#...#\n.....\n.....\n.....\n#...#"), 1), 1)

    @pending
    def test_part1_one_square_offset(self):
        self.assertEqual(answer(solve(".#..#\n.....\n.....\n.#..#"), 1), 1)

    @pending
    def test_part1_one_square_small(self):
        self.assertEqual(answer(solve(".....\n.....\n.....\n.##..\n.##..\n....."), 1), 1)

    @pending
    def test_part1_one_square_extra_trees(self):
        self.assertEqual(answer(solve("#.###\n.##.#\n##.##\n.#.#.\n.##.#"), 1), 1)

    @pending
    def test_part1_two_nested_squares(self):
        self.assertEqual(answer(solve("#..#\n.##.\n.##.\n#..#"), 1), 2)

    @pending
    def test_part1_two_overlapping_squares(self):
        self.assertEqual(answer(solve("#...#\n.....\n..#.#\n.....\n#.#.#"), 1), 2)

    @pending
    def test_part1_two_offset_squares(self):
        puzzle_input = "#...#..\n.......\n..#...#\n.......\n#...#..\n.......\n..#...#"
        self.assertEqual(answer(solve(puzzle_input), 1), 2)

    @pending
    def test_part1_two_small_squares(self):
        self.assertEqual(answer(solve(".##..\n.##.#\n.....\n#.##.\n..##."), 1), 2)

    @pending
    def test_part1_five_squares(self):
        self.assertEqual(answer(solve("#.#.#\n.....\n#.#.#\n.....\n#.#.#"), 1), 5)

    @pending
    def test_part1_thirty_squares(self):
        self.assertEqual(answer(solve("#####\n#####\n#####\n#####\n#####"), 1), 30)

    @pending
    def test_part2_one_square_aligned(self):
        self.assertEqual(answer(solve("#...#\n.....\n.....\n.....\n#...#"), 2), 1)

    @pending
    def test_part2_one_square_rotated(self):
        self.assertEqual(answer(solve(".#...\n....#\n.....\n#....\n...#."), 2), 1)

    @pending
    def test_part2_one_square_diamond(self):
        self.assertEqual(answer(solve("..#..\n.....\n#...#\n.....\n..#.."), 2), 1)

    @pending
    def test_part2_one_square_large_rotated(self):
        puzzle_input = "....#..\n.......\n#......\n.......\n......#\n.......\n..#...."
        self.assertEqual(answer(solve(puzzle_input), 2), 1)

    @pending
    def test_part2_six_squares_aligned(self):
        puzzle_input = "#..#..#\n.......\n.......\n#..#..#\n.......\n.......\n#..#..#"
        self.assertEqual(answer(solve(puzzle_input), 2), 6)

    @pending
    def test_part2_six_squares_rotated(self):
        puzzle_input = "..#....\n....#..\n.#....#\n...#...\n#....#.\n..#....\n....#.."
        self.assertEqual(answer(solve(puzzle_input), 2), 6)

    @pending
    def test_part2_five_squares(self):
        self.assertEqual(answer(solve("#.###\n.##.#\n##.##\n.#.#.\n.##.#"), 2), 5)

    @pending
    def test_part2_196_squares(self):
        puzzle_input = "#######\n#######\n#######\n#######\n#######\n#######\n#######"
        self.assertEqual(answer(solve(puzzle_input), 2), 196)


FullInputTests = full_input_tests(2026, 3, solve)