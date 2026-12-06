"""Advent of Code 2026, day 3."""
from collections import defaultdict
from itertools import combinations

from advent_of_code.answers import print_answers, UNSOLVED


def part1(trees: set[tuple[int, int]], trees_by_row: dict[int, list[int]]) -> int:
    """Count grid-aligned squares with a tree at each corner.

    Args:
        trees: Tree coordinates as (row, column) pairs.
        trees_by_row: Tree columns grouped by row, sorted from left to right.

    Returns:
        The number of grid-aligned squares formed by trees.
    """
    square_count = 0
    for row, columns in trees_by_row.items():
        for left, right in combinations(columns, 2):
            bottom = row + right - left
            if (bottom, left) in trees and (bottom, right) in trees:
                square_count += 1
    return square_count


def part2(trees: set[tuple[int, int]]) -> int:
    """Count squares of any orientation with a tree at each corner.

    Args:
        trees: Tree coordinates as (row, column) pairs.

    Returns:
        The number of squares formed by trees.
    """
    matching_sides = 0
    for first, second in combinations(trees, 2) :
        row_offset = second[0] - first[0]
        column_offset = second[1] - first[1]

        for direction in (1, -1):
            rotated_row = direction * column_offset
            rotated_column = -direction * row_offset

            third = (
                first[0] + rotated_row,
                first[1] + rotated_column
            )
            fourth = (
                second[0] + rotated_row,
                second[1] + rotated_column
            )

            if third in trees and fourth in trees:
                matching_sides += 1

    return matching_sides // 4


def solve(puzzle_input: str) -> tuple[int, int]:
    """Solve both parts of Day 3.

    Args:
        puzzle_input: A grid of cells, with "#" marking a tree.

    Returns:
        A tuple containing the answers to parts 1 and 2, in that order.

    """

    grid: list[list[str]] = [list(row) for row in puzzle_input.splitlines()]

    trees = {
        (row, column)
        for row, cells in enumerate(grid)
        for column, cell in enumerate(cells)
        if cell == "#"
    }

    trees_by_row = defaultdict(list)
    for row, column in sorted(trees):
        trees_by_row[row].append(column)

    return part1(trees, trees_by_row), part2(trees)


if __name__ == "__main__":
    print_answers(2026, 3, solve)
