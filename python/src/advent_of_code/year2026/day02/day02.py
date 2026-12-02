"""Advent of Code 2026, day 2."""
from collections import Counter

from advent_of_code.answers import print_answers

COLORS = "roygbv"


def part1(program: str) -> int:
    """Return the distance traveled by following the instructions in order.

    Args:
        program: Waypoint color instructions using the letters in COLORS.

    Returns:
        The total distance traveled, starting at a red waypoint.
    """
    distance = 0
    current_position = 0
    for target in program:
        target_position = COLORS.index(target)
        distance += (target_position - current_position) % len(COLORS) or len(COLORS)
        current_position = target_position
    return distance


def part2(program: str) -> int:
    """Return the distance traveled by choosing the furthest available move.

    Args:
        program: Waypoint color instructions using the letters in COLORS.

    Returns:
        The total distance traveled, starting at a red waypoint.
    """
    remaining = Counter(program)
    current_position = 0
    total_distance = 0

    for _ in program:
        # Find the instruction resulting in the largest distance traveled based upon current position
        for distance in range(len(COLORS), 0, -1):
            next_position = (current_position + distance) % len(COLORS)
            color = COLORS[next_position]

            if remaining[color] > 0:
                remaining[color] -= 1
                current_position = next_position
                total_distance += distance
                break
    return total_distance


def solve(puzzle_input: str) -> tuple[int, int]:
    """Solve both parts of Day 2.

    Args:
        puzzle_input: Waypoint color instructions using the letters in COLORS.

    Returns:
        A tuple containing the answers to parts 1 and 2.

    """
    return part1(puzzle_input), part2(puzzle_input)

if __name__ == "__main__":
    print_answers(2026, 2, solve)
