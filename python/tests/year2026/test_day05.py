"""Tests for Advent of Code 2026, day 5."""

import unittest
from functools import reduce

from advent_of_code.testing import full_input_tests, pending
from advent_of_code.year2026.day05 import (
    all_reachable_numbers,
    on_display,
    parse_button,
    part1,
    part2,
    reachable_numbers,
)

EXAMPLE_BUTTONS = "[9] [*9] [/2] [1->9] [oct] [bksp]"
# fmt: off
EXAMPLE_REACHABLE = {
    0, 1, 2, 4, 5, 8, 9, 11, 13, 36, 40,
    49, 81, 89, 99, 119, 121, 143, 729, 819, 891, 999,
}
# fmt: on


def press(value: int, button: str) -> int:
    """Press one button, given as text, on the displayed value."""
    return parse_button(button)(value)


def press_in_order(buttons: list[str]) -> int:
    """Press buttons one after another, starting from 0."""
    return reduce(press, buttons, 0)


class ButtonTests(unittest.TestCase):
    """Check each kind of button against its worked examples."""

    def check_presses(self, cases):
        """Check (displayed value, button, expected value) cases one by one."""
        for value, button, expected in cases:
            actual = press(value, button)  # outside subTest so a stub still skips
            with self.subTest(value=value, button=button):
                self.assertEqual(actual, expected)

    def test_append_digits(self):
        """Appending replaces a 0 and otherwise adds digits on the right."""
        self.check_presses([(0, "[3]", 3), (3, "[3]", 33)])

    def test_multiply(self):
        """Multiplying leaves 0 alone."""
        self.check_presses([(0, "[*11]", 0), (123, "[*11]", 1353)])

    def test_divide_rounds_down(self):
        """Dividing rounds down."""
        self.check_presses([(118, "[/7]", 16), (16, "[/7]", 2)])

    def test_replace_digits(self):
        """Replacing changes every matching digit, including a lone 0."""
        self.check_presses([(101, "[1->8]", 808), (0, "[0->8]", 8)])

    def test_octal(self):
        """Octal shows the value's base-8 digits."""
        self.check_presses([(123, "[oct]", 173), (173, "[oct]", 255)])

    def test_backspace(self):
        """Backspace drops the last digit and stops at 0."""
        self.check_presses([(26, "[bksp]", 2), (2, "[bksp]", 0), (0, "[bksp]", 0)])

    @pending
    def test_example_press_sequences(self):
        """Check some of the example's listed ways to reach a number."""
        cases = [
            (["[9]", "[oct]", "[bksp]"], 1),
            (["[9]", "[9]", "[/2]"], 49),
            (["[9]", "[oct]", "[oct]"], 13),
            (["[9]", "[*9]", "[1->9]"], 89),
            (["[9]", "[*9]", "[9]"], 819),
        ]
        for buttons, expected in cases:
            actual = press_in_order(buttons)
            with self.subTest(buttons=buttons):
                self.assertEqual(actual, expected)


class DisplayLimitTests(unittest.TestCase):
    """Check that the four-digit screen stops a button from overflowing it."""

    @pending
    def test_button_does_nothing_past_four_digits(self):
        """Doubling 4096 fits on the screen; doubling 8192 would not."""
        for value, expected in [(4096, 8192), (8192, 8192)]:
            actual = on_display(parse_button("[*2]"), value)
            with self.subTest(value=value):
                self.assertEqual(actual, expected)

    @pending
    def test_single_button_stops_at_the_screen_limit(self):
        """A lone [9] can only fill the screen with nines (derived, not on the page)."""
        buttons = [parse_button("[9]")]
        self.assertEqual(all_reachable_numbers(buttons), {0, 9, 99, 999, 9999})


class ExampleTests(unittest.TestCase):
    """Check the published Day 5 examples."""

    def test_reachable_numbers_in_three_presses(self):
        """Check every number the example buttons reach in at most three presses."""
        buttons = [parse_button(button) for button in EXAMPLE_BUTTONS.split()]
        self.assertEqual(reachable_numbers(buttons, 3), EXAMPLE_REACHABLE)

    @pending
    def test_part1_sum_of_numbers_reachable_in_three_presses(self):
        """Check the sum of distinct numbers reachable with the example buttons."""
        self.assertEqual(part1(EXAMPLE_BUTTONS), 4268)

    @pending
    def test_part2_sum_of_every_reachable_number(self):
        """Check the sum with any number of presses on the four-digit screen."""
        self.assertEqual(part2(EXAMPLE_BUTTONS), 35332647)


FullInputTests = full_input_tests(2026, 5, part1, part2)
