"""Advent of Code 2026, day 7."""
import re

from sympy import Expr, Symbol, solve

from advent_of_code.answers import print_answers

LITERAL_LOCATION_REGEX = re.compile(r"(\w+) is at (\d+),(\d+)")
RELATIVE_LOCATION_REGEX = re.compile(
    r"(\w+) is ([+|-]\d+),([+|-]\d+) from (\w+)",
)
BETWEEN_LOCATION_REGEX = re.compile(r"(\w+) is between (\w+) and (\w+)")




def construct_equations(puzzle_input: str) -> tuple[list[Expr], list[Expr]]:
    """Build coordinate equations with absolute locations substituted.

    Args:
        puzzle_input: Named location instructions, one per line.

    Returns:
        Lists of x and y expressions, each equal to zero for a valid solution.

    Raises:
        ValueError: If a line is not a recognized location instruction.
    """
    known_x: dict[Symbol, int] = {}
    known_y: dict[Symbol, int] = {}
    equations_x: list[Expr] = []
    equations_y: list[Expr] = []
    for puzzle_line in puzzle_input.splitlines():
        if match := LITERAL_LOCATION_REGEX.fullmatch(puzzle_line):
            name, x, y = match.groups()
            known_x[Symbol(name)] = int(x)
            known_y[Symbol(name)] = int(y)
        elif match := RELATIVE_LOCATION_REGEX.fullmatch(puzzle_line):
            name, relative_x, relative_y, relative_to = match.groups()
            origin = Symbol(relative_to)
            destination = Symbol(name)
            equations_x.append(origin + int(relative_x) - destination)
            equations_y.append(origin + int(relative_y) - destination)
        elif match := BETWEEN_LOCATION_REGEX.fullmatch(puzzle_line):
            name, first_location, second_location = match.groups()
            midpoint = Symbol(name)
            expression = Symbol(first_location) + Symbol(second_location) - 2 * midpoint
            equations_x.append(expression)
            equations_y.append(expression)
        else:
            raise ValueError(f"Unrecognized location instruction: {puzzle_line!r}")

    substitutions_x = list(known_x.items())
    substitutions_y = list(known_y.items())
    return (
        [equation.subs(substitutions_x) for equation in equations_x],
        [equation.subs(substitutions_y) for equation in equations_y],
    )

def solve_location(puzzle_input: str, name: str) -> str:
    """Find the coordinates of a named location from the equation system.

    Args:
        puzzle_input: Named locations and their relationships, one per line.
        name: Name of the location to find.

    Returns:
        The location's coordinates as "x,y".
    """
    equations_x, equations_y = construct_equations(puzzle_input)
    x = solve(equations_x)[Symbol(name)]
    y = solve(equations_y)[Symbol(name)]
    return f"{x},{y}"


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
