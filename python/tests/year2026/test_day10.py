from unittest import TestCase

from advent_of_code.year2026.day10 import parse_mazes, part1, shelter_robots


class Day10Test(TestCase):
    BOARD = """
###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################
"""

    def test_part1(self) -> None:
        answer = part1(self.BOARD)
        self.assertEqual(48384, answer)

    def test_sheltering_robots_populates_distances(self) -> None:
        mazes = parse_mazes(self.BOARD)
        self.assertEqual([28, 36, 48], [shelter_robots(maze) for maze in mazes])
        self.assertEqual(
            [8, 8, 12],
            [mazes[0].maze[row][column] for row, column in mazes[0].robots],
        )
        self.assertEqual(0, mazes[0].maze[5][5])
        self.assertEqual(-1, mazes[0].maze[1][2])
        self.assertEqual([(1, 1), (1, 7), (1, 13)], mazes[0].robots)
        self.assertEqual([(5, 5), (5, 11), (5, 17)], mazes[0].shelter)

    def test_parse_distance_grids(self) -> None:
        mazes = parse_mazes(self.BOARD)
        self.assertEqual(3, len(mazes))
        self.assertEqual([7, 7, 9], [len(maze.maze) for maze in mazes])
        self.assertEqual([(1, 1), (1, 7), (1, 13)], mazes[0].robots)
        self.assertEqual([(5, 5), (5, 11), (5, 17)], mazes[0].shelter)
        self.assertEqual(-1, mazes[0].maze[0][0])
        expected_row = [-1 if char == "#" else -2 for char in "#@#...#@....#@....#"]
        self.assertEqual(expected_row, mazes[0].maze[1])
        self.assertEqual(0, mazes[0].maze[5][5])
