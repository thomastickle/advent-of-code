"""Advent of Code 2026, day 3."""
from collections import defaultdict
from itertools import combinations

from advent_of_code.answers import print_answers


def count_aligned_squares(trees: set[tuple[int, int]], trees_by_row: dict[int, list[int]]) -> int:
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


def count_squares(trees: set[tuple[int, int]]) -> int:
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


def parse_trees(puzzle_input: str) -> set[tuple[int, int]]:
    """Find the trees in the grid.

    Args:
        puzzle_input: A grid of cells, with "#" marking a tree.

    Returns:
        Tree coordinates as (row, column) pairs.
    """
    grid: list[list[str]] = [list(row) for row in puzzle_input.splitlines()]

    return {
        (row, column)
        for row, cells in enumerate(grid)
        for column, cell in enumerate(cells)
        if cell == "#"
    }


def group_by_row(trees: set[tuple[int, int]]) -> dict[int, list[int]]:
    """Group tree columns by row.

    Args:
        trees: Tree coordinates as (row, column) pairs.

    Returns:
        Tree columns for each row, sorted from left to right.
    """
    trees_by_row = defaultdict(list)
    for row, column in sorted(trees):
        trees_by_row[row].append(column)
    return trees_by_row


def part1(puzzle_input: str) -> int:
    """Count grid-aligned squares with a tree at each corner.

    Args:
        puzzle_input: A grid of cells, with "#" marking a tree.
    """
    trees = parse_trees(puzzle_input)
    return count_aligned_squares(trees, group_by_row(trees))


def part2(puzzle_input: str) -> int:
    """Count squares of any orientation with a tree at each corner.

    Args:
        puzzle_input: A grid of cells, with "#" marking a tree.
    """
    return count_squares(parse_trees(puzzle_input))


if __name__ == "__main__":
    print_answers(2026, 3, part1, part2)
