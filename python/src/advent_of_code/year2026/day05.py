"""Advent of Code 2026, day 5."""

import re
from collections.abc import Callable

from advent_of_code.answers import print_answers

type Operation = Callable[..., int]
type Button = Callable[[int], int]


def append(value: int, digits: str) -> int:
    return int(f"{value}{digits}")


def multiply(value: int, factor: str) -> int:
    return value * int(factor)


def divide(value: int, divisor: str) -> int:
    return value // int(divisor)


def replace(value: int, old: str, new: str) -> int:
    return int(f"{value}".replace(old, new))


def convert_to_oct(value: int) -> int:
    return int(oct(value)[2:])


def backspace(value: int) -> int:
    return value // 10


BUTTONS: list[tuple[re.Pattern[str], Operation]] = [
    (re.compile(r"\[(\d+)\]"), append),
    (re.compile(r"\[\*(\d+)\]"), multiply),
    (re.compile(r"\[\/(\d+)\]"), divide),
    (re.compile(r"\[(\w+)->(\w+)\]"), replace),
    (re.compile(r"\[oct\]"), convert_to_oct),
    (re.compile(r"\[bksp\]"), backspace),
]


def parse_button(button: str) -> Button:
    for pattern, operation in BUTTONS:
        if found := pattern.fullmatch(button):
            arguments = found.groups()
            return lambda value: operation(value, *arguments)
    raise ValueError(f"Unrecognized button: {button}")


def reachable_numbers(buttons: list[Button], max_presses: int) -> set[int]:
    reachable = {0}
    latest = {0}
    for _ in range(max_presses):
        latest = {button(value) for value in latest for button in buttons}
        reachable |= latest
    return reachable


def part1(puzzle_input: str) -> int:
    buttons = [parse_button(button) for button in puzzle_input.split()]
    return sum(reachable_numbers(buttons, 3))


def part2(puzzle_input: str) -> int:
    raise NotImplementedError("not implemented")


if __name__ == "__main__":
    print_answers(2026, 5, part1, part2)
