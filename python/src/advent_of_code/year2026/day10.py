"""Advent of Code 2026, day 10."""

from collections import deque
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from itertools import groupby
from math import prod

from advent_of_code.answers import print_answers

type Coordinate = tuple[int, int]

DIRECTIONS: tuple[Coordinate, ...] = ((-1, 0), (1, 0), (0, -1), (0, 1))
CRYSTAL = -1
UNVISITED = -2
SHELTER = 0


@dataclass
class Maze:
    maze: list[list[int]]
    robots: list[Coordinate]
    shelter: list[Coordinate]


def unvisited_neighbors(
    grid: list[list[int]], position: Coordinate
) -> Iterator[Coordinate]:
    """Yield unvisited traversable neighbors of a grid position.

    Args:
        grid: The region's distance grid.
        position: The current row and column.

    Yields:
        Coordinates of neighboring unvisited paths.
    """
    row, column = position
    for row_offset, column_offset in DIRECTIONS:
        next_row = row + row_offset
        next_column = column + column_offset
        if (
            0 <= next_row < len(grid)
            and 0 <= next_column < len(grid[next_row])
            and grid[next_row][next_column] == UNVISITED
        ):
            yield next_row, next_column


def populate_shelter_distances(maze: Maze) -> None:
    """Fill the maze's distance grid using BFS from every shelter.

    Args:
        maze: The region whose reachable paths are updated in place with their
            shortest distances to a shelter.
    """
    grid = maze.maze
    queue = deque(maze.shelter)

    while queue:
        row, column = queue.popleft()
        distance = grid[row][column] + 1
        for next_row, next_column in unvisited_neighbors(grid, (row, column)):
            grid[next_row][next_column] = distance
            queue.append((next_row, next_column))


def shelter_robots(maze: Maze) -> int:
    """Sum the shortest shelter distances for independently isolated robots.

    Args:
        maze: A region with isolated robot paths and a distance grid to populate.

    Returns:
        The total number of instructions for the region.

    Raises:
        ValueError: If a robot cannot reach a shelter.
    """
    populate_shelter_distances(maze)
    moves = 0
    for row, column in maze.robots:
        distance = maze.maze[row][column]
        if distance == UNVISITED:
            raise ValueError(f"Robot at {(row, column)} cannot reach a shelter")
        moves += distance
    return moves


type State = tuple[Coordinate, ...]
type QueueEntry = tuple[int, int, State]
type PriorityQueue = list[QueueEntry]


def parse_maze(lines: Iterable[str]) -> Maze:
    """Parse one region into its distance grid and robot and shelter coordinates.

    Args:
        lines: The nonempty rows of a region.

    Returns:
        A maze with -1 for crystals, -2 for unvisited paths, and 0 for shelters
        in its integer distance grid.
    """
    maze = Maze([], [], [])
    locations: dict[str, list[Coordinate]] = {"@": maze.robots, "S": maze.shelter}
    initial_costs = {"#": CRYSTAL, ".": UNVISITED, "@": UNVISITED, "S": SHELTER}

    for row, line in enumerate(lines):
        costs: list[int] = []
        for column, char in enumerate(line):
            costs.append(initial_costs[char])
            if char in locations:
                locations[char].append((row, column))
        maze.maze.append(costs)

    return maze


def parse_mazes(puzzle_input: str) -> list[Maze]:
    """Parse blank-line-separated regions with initial distance grids.

    Args:
        puzzle_input: The regions as multiline text.

    Returns:
        One Maze per region, including its integer distance grid and locations.
    """
    return [
        parse_maze(lines)
        for has_rows, lines in groupby(
            puzzle_input.splitlines(), key=lambda line: line != ""
        )
        if has_rows
    ]


def part1(puzzle_input: str) -> int:
    """Multiply the minimum instruction counts for each region.

    Args:
        puzzle_input: The maze grids separated by blank lines.

    Returns:
        The product of the regions' instruction counts.
    """
    return prod(shelter_robots(maze) for maze in parse_mazes(puzzle_input))


def part2(puzzle_input: str) -> int:
    """Find the minimum broadcast instruction counts for each region.

    Args:
        puzzle_input: The maze grids separated by blank lines.

    Returns:
        The product of the regions' broadcast instruction counts.
    """
    raise NotImplementedError("not implemented")


if __name__ == "__main__":
    print_answers(2026, 10, part1, part2)
