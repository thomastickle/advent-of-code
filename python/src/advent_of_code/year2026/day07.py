"""Advent of Code 2026, day 7.

Every instruction is a linear equation between locations. Each mentions at most
three locations, so a small sparse Gaussian elimination over exact fractions
solves the whole system in milliseconds.
"""

import re
from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction
from functools import cache

from advent_of_code.answers import print_answers

LITERAL_LOCATION_REGEX = re.compile(r"(\w+) is at (\d+),(\d+)")
RELATIVE_LOCATION_REGEX = re.compile(r"(\w+) is ([+-]\d+),([+-]\d+) from (\w+)")
BETWEEN_LOCATION_REGEX = re.compile(r"(\w+) is between (\w+) and (\w+)")

type Number = Fraction | int


@dataclass(frozen=True)
class Point:
    """A pair of exact coordinates that adds and scales like a vector."""

    x: Number
    y: Number

    def __add__(self, other: Point) -> Point:
        return Point(self.x + other.x, self.y + other.y)

    def __neg__(self) -> Point:
        return Point(-self.x, -self.y)

    def __mul__(self, factor: Number) -> Point:
        return Point(self.x * factor, self.y * factor)

    def __str__(self) -> str:
        return f"{self.x},{self.y}"


@dataclass
class Combination:
    """A sum of coefficient * location, plus a constant point.

    An equation is a combination equal to zero; a solved location is defined as
    equal to a combination of other locations.
    """

    terms: Mapping[str, Number]
    constant: Point


def point(x: str, y: str) -> Point:
    """Read a point from its two coordinate strings."""
    return Point(Fraction(x), Fraction(y))


def combination(constant: Point, *terms: tuple[str, int]) -> Combination:
    """Collect (location, coefficient) pairs, merging repeats and dropping zeros."""
    collected: dict[str, Number] = {}
    add_terms(collected, dict(terms), 1)
    return Combination(collected, constant)


def literal_location(name: str, x: str, y: str) -> Combination:
    """A location given directly: name - (x, y) = 0."""
    return combination(-point(x, y), (name, 1))


def relative_location(name: str, x: str, y: str, origin: str) -> Combination:
    """A location offset from another: origin + (x, y) - name = 0."""
    return combination(point(x, y), (origin, 1), (name, -1))


def between_location(name: str, first: str, second: str) -> Combination:
    """A location halfway between two others: first + second - 2 * name = 0."""
    return combination(Point(0, 0), (first, 1), (second, 1), (name, -2))


LOCATIONS = [
    (LITERAL_LOCATION_REGEX, literal_location),
    (RELATIVE_LOCATION_REGEX, relative_location),
    (BETWEEN_LOCATION_REGEX, between_location),
]


def construct_equation(puzzle_line: str) -> Combination:
    """Turn one location instruction into a combination equal to zero.

    Raises:
        ValueError: If the line is not a recognized location instruction.
    """
    for pattern, equation in LOCATIONS:
        if match := pattern.fullmatch(puzzle_line):
            return equation(*match.groups())
    raise ValueError(f"Unrecognized location instruction: {puzzle_line!r}")


def construct_equations(puzzle_input: str) -> list[Combination]:
    """Build one equation per instruction line."""
    return [construct_equation(line) for line in puzzle_input.splitlines()]


def add_terms(
    terms: dict[str, Number], extra: Mapping[str, Number], factor: Number
) -> None:
    """Add factor * extra into terms in place, removing terms that cancel."""
    for name, coefficient in extra.items():
        total = terms.get(name, 0) + factor * coefficient
        if total:
            terms[name] = total
        else:
            terms.pop(name, None)


def without_solved(
    equation: Combination, solved: dict[str, Combination]
) -> Combination:
    """Rewrite an equation using only locations that have not been solved for."""
    terms = dict(equation.terms)
    constant = equation.constant
    while solved_names := [name for name in terms if name in solved]:
        for name in solved_names:
            # An earlier substitution in this pass may have canceled it.
            if coefficient := terms.pop(name, 0):
                add_terms(terms, solved[name].terms, coefficient)
                constant += solved[name].constant * coefficient
    return Combination(terms, constant)


def solved_for(equation: Combination, name: str) -> Combination:
    """Rearrange an equation equal to zero into a definition of one location."""
    scale = Fraction(-1) / equation.terms[name]
    others = {
        other: coefficient * scale
        for other, coefficient in equation.terms.items()
        if other != name
    }
    return Combination(others, equation.constant * scale)


@cache
def eliminate(puzzle_input: str) -> dict[str, Combination]:
    """Row-reduce the instructions into one definition per solved location.

    Short equations go first, which keeps the definitions short. Cached so both
    parts share the work for the same input.
    """
    solved: dict[str, Combination] = {}
    equations = construct_equations(puzzle_input)
    for equation in sorted(equations, key=lambda candidate: len(candidate.terms)):
        reduced = without_solved(equation, solved)
        if reduced.terms:
            name = min(reduced.terms)
            solved[name] = solved_for(reduced, name)
    return solved


def locate(solved: dict[str, Combination], target: str) -> Point:
    """Back-substitute definitions until the target's point is known.

    Raises:
        ValueError: If the instructions do not pin the target down.
    """

    @cache
    def location(name: str) -> Point:
        if name not in solved:
            raise ValueError(f"{name} is not fixed by the instructions")
        definition = solved[name]
        return sum(
            (location(other) * c for other, c in definition.terms.items()),
            definition.constant,
        )

    return location(target)


def solve_location(puzzle_input: str, name: str) -> str:
    """Find the coordinates of a named location as "x,y"."""
    return str(locate(eliminate(puzzle_input), name))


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
