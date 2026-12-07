import unittest

from advent_of_code.testing import full_input_tests, pending
from advent_of_code.year2026.day01.day01 import part1, part2


EXAMPLE_INPUT = """\
57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76
"""


class ExampleTests(unittest.TestCase):
    """Check the published Day 1 examples."""

    @pending
    def test_part1(self):
        """Check the product of the most common IDs in the example."""
        self.assertEqual(part1(EXAMPLE_INPUT), 186276)

    @pending
    def test_part2(self):
        """Check the product of the least common IDs in the example."""
        self.assertEqual(part2(EXAMPLE_INPUT), 193050)


FullInputTests = full_input_tests(2026, 1, part1, part2)
