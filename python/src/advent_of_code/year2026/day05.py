"""Advent of Code 2026, day 5."""

import re
from collections.abc import Callable

from advent_of_code.answers import print_answers

type Operation = Callable[..., int]
type Button = Callable[[int], int]


def append(value: int, digits: str) -> int:
    """Type digits after the displayed value; a displayed 0 is replaced."""
    return int(f"{value}{digits}")


def multiply(value: int, factor: str) -> int:
    """Multiply the displayed value by the factor."""
    return value * int(factor)


def divide(value: int, divisor: str) -> int:
    """Divide the displayed value by the divisor, rounding down."""
    return value // int(divisor)


def replace(value: int, old: str, new: str) -> int:
    """Replace every occurrence of the old digits with the new ones."""
    return int(f"{value}".replace(old, new))


def convert_to_oct(value: int) -> int:
    """Show the value's octal digits as a decimal number."""
    return int(oct(value)[2:])


def backspace(value: int) -> int:
    """Drop the last digit; a single digit becomes 0."""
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
    """Turn a button's label into a function that presses it.

    The label's numbers are captured once here, so pressing only needs the value.

    Args:
        button: A label such as "[9]", "[*9]", "[1->9]" or "[bksp]".

    Returns:
        A function from the displayed value to the value after the press.

    Raises:
        ValueError: If the label matches none of the known buttons.
    """
    for pattern, operation in BUTTONS:
        if found := pattern.fullmatch(button):
            arguments = found.groups()
            return lambda value: operation(value, *arguments)
    raise ValueError(f"Unrecognized button: {button}")


def reachable_numbers(buttons: list[Button], max_presses: int) -> set[int]:
    """Find every number the buttons can show within a number of presses.

    Each pass presses every button on the numbers the previous pass reached.

    Args:
        buttons: Parsed buttons.
        max_presses: Most presses allowed, starting from 0 on the screen.

    Returns:
        Every distinct number reachable, including the starting 0.
    """
    reachable = {0}
    latest = {0}
    for _ in range(max_presses):
        latest = {button(value) for value in latest for button in buttons}
        reachable |= latest
    return reachable


def part1(puzzle_input: str) -> int:
    """Sum the distinct numbers reachable in at most three presses."""
    buttons = [parse_button(button) for button in puzzle_input.split()]
    return sum(reachable_numbers(buttons, 3))


def on_display(button: Button, value: int) -> int:
    """Press a button on the four-digit screen.

    Args:
        button: A parsed button.
        value: The displayed value.

    Returns:
        The value after the press, or the unchanged value if the result would
        need more than four digits.
    """
    next_val = button(value)
    if next_val > 9999:
        return value
    return next_val


def all_reachable_numbers(buttons: list[Button]) -> set[int]:
    """Find every number the buttons can show, in any number of presses.

    Each pass only presses buttons on numbers that are new, so every number is
    expanded once, and the search ends when a pass finds nothing new.

    Args:
        buttons: Parsed buttons; the four-digit screen limit is applied here.

    Returns:
        Every distinct number reachable, including the starting 0.
    """
    reachable = {0}
    latest = {0}
    while latest:
        pressed = {on_display(button, value) for value in latest for button in buttons}
        latest = pressed - reachable
        reachable |= latest
    return reachable


def part2(puzzle_input: str) -> int:
    """Sum every distinct number reachable in any number of presses."""
    buttons = [parse_button(button) for button in puzzle_input.split()]
    return sum(all_reachable_numbers(buttons))


if __name__ == "__main__":
    print_answers(2026, 5, part1, part2)
