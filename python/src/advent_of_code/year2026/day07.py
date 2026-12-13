"""Advent of Code 2026, day 7.

Each location is one complex number, x + y*i, so a single system of equations
carries both coordinates at once.
"""

import re

from sympy import Expr, I, Symbol, im, linsolve
from sympy import re as real_part

from advent_of_code.answers import print_answers

LITERAL_LOCATION_REGEX = re.compile(r"(\w+) is at (\d+),(\d+)")
RELATIVE_LOCATION_REGEX = re.compile(r"(\w+) is ([+-]\d+),([+-]\d+) from (\w+)")
BETWEEN_LOCATION_REGEX = re.compile(r"(\w+) is between (\w+) and (\w+)")


def point(x: str, y: str) -> Expr:
    """Combine two coordinates into the complex number x + y*i."""
    return int(x) + int(y) * I


def literal_location(name: str, x: str, y: str) -> Expr:
    """A location given directly: name = (x, y)."""
    return Symbol(name) - point(x, y)


def relative_location(name: str, x: str, y: str, origin: str) -> Expr:
    """A location offset from another: name = origin + (x, y)."""
    return Symbol(origin) + point(x, y) - Symbol(name)


def between_location(name: str, first: str, second: str) -> Expr:
    """A location halfway between two others: 2 * name = first + second."""
    return Symbol(first) + Symbol(second) - 2 * Symbol(name)


LOCATIONS = [
    (LITERAL_LOCATION_REGEX, literal_location),
    (RELATIVE_LOCATION_REGEX, relative_location),
    (BETWEEN_LOCATION_REGEX, between_location),
]


def construct_equation(puzzle_line: str) -> Expr:
    """Turn one location instruction into an expression equal to zero.

    Raises:
        ValueError: If the line is not a recognized location instruction.
    """
    for pattern, equation in LOCATIONS:
        if match := pattern.fullmatch(puzzle_line):
            return equation(*match.groups())
    raise ValueError(f"Unrecognized location instruction: {puzzle_line!r}")


def construct_equations(puzzle_input: str) -> list[Expr]:
    """Build one equation per instruction, each equal to zero when solved.

    Args:
        puzzle_input: Named location instructions, one per line.

    Returns:
        Expressions over complex location symbols.
    """
    return [construct_equation(line) for line in puzzle_input.splitlines()]


def solve_location(puzzle_input: str, name: str) -> str:
    """Find the coordinates of a named location from the equation system.

    linsolve treats the system as linear, which is far faster than the general
    solve for hundreds of equations.

    Args:
        puzzle_input: Named locations and their relationships, one per line.
        name: Name of the location to find.

    Returns:
        The location's coordinates as "x,y".
    """
    equations = construct_equations(puzzle_input)
    locations = sorted(set().union(*(eq.free_symbols for eq in equations)), key=str)
    (solution,) = linsolve(equations, locations)
    location = dict(zip(locations, solution))[Symbol(name)]
    return f"{real_part(location)},{im(location)}"


def part1(puzzle_input: str) -> str:
    """Find the coordinates of the shovel.

    Args:
        puzzle_input: Named locations and their relationships, one per line.

    Returns:
        The shovel's coordinates as "x,y".
    """
    return solve_location(puzzle_input, "SHOVEL")


def part2(puzzle_input: str, solve_for: str = "X") -> str:
    """Find the coordinates of X or another requested location.

    Args:
        puzzle_input: Named locations and their relationships, one per line.
        solve_for: Name of the location to find; defaults to X.

    Returns:
        The location's coordinates as "x,y".
    """
    return solve_location(puzzle_input, solve_for)


if __name__ == "__main__":
    print_answers(2026, 7, part1, part2)
