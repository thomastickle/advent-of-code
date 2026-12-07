"""Helpers for testing unfinished puzzles and private inputs."""

from functools import wraps
from unittest import SkipTest

from advent_of_code.answers import is_not_implemented
from advent_of_code.input import input_path, read_expected, read_input


def pending(function):
    """Skip a test when an unfinished part raises the standard stub error.

    Args:
        function: Test function to wrap.

    Returns:
        A function that skips only for NotImplementedError("not implemented").
    """

    @wraps(function)
    def wrapper(*args, **kwargs):
        """Run the test and turn the standard unfinished-part error into a skip."""
        try:
            return function(*args, **kwargs)
        except NotImplementedError as error:
            if not is_not_implemented(error):
                raise
            raise SkipTest("not implemented") from error

    return wrapper


def full_input_tests(year, day, part1, part2):
    """Create tests that check each part against its recorded full-input answer.

    Args:
        year: Puzzle year used to find the input and recorded answers.
        day: Puzzle day, from 1 to 25.
        part1: Solver for part 1, accepting the puzzle input.
        part2: Solver for part 2, or None on day 25, which has no part 2 puzzle.

    Returns:
        A test case class named for the year and day.
    """
    import unittest

    solvers = {1: part1, 2: part2}

    class FullInputTests(unittest.TestCase):
        """Check recorded answers against each part's full-input result."""

        @classmethod
        def setUpClass(cls):
            """Read the input and expected answers for this day's tests."""
            cls.puzzle_input = read_input(year, day)
            cls.expected = read_expected(year, day)

        @pending
        def check_part(self, part):
            """Check a part, skipping if its input or expected answer is unavailable.

            Args:
                part: Part number, either 1 or 2.
            """
            if day == 25 and part == 2:
                self.skipTest("day 25 has no part 2 puzzle")
            if self.puzzle_input is None:
                self.skipTest(f"no input at {input_path(year, day)}")
            key = f"part{part}"
            if key not in self.expected:
                self.skipTest("expected answer not recorded yet")
            self.assertEqual(solvers[part](self.puzzle_input), self.expected[key])

        def test_part1(self):
            """Check the recorded answer for part 1."""
            self.check_part(1)

        def test_part2(self):
            """Check the recorded answer for part 2."""
            self.check_part(2)

    FullInputTests.__qualname__ = f"FullInputTests{year}Day{day:02}"
    return FullInputTests
