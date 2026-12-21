"""Check the hierarchical reporter's grouping and outcome reporting."""

import io
import unittest
from unittest.mock import patch

from advent_of_code.test_runner import (
    PROJECT_ROOT,
    HierarchicalRunner,
    expand_test_selection,
)


class TestRunnerTests(unittest.TestCase):
    def test_examples_and_full_inputs_share_day_heading(self) -> None:
        example = unittest.FunctionTestCase(lambda: None)
        full_input = unittest.FunctionTestCase(lambda: None)
        stream = io.StringIO()
        runner = HierarchicalRunner(stream=stream, verbosity=2)
        with (
            patch.object(
                example,
                "id",
                return_value="tests.year2026.test_day10.ExampleTests.test_part1",
            ),
            patch.object(
                full_input,
                "id",
                return_value="advent_of_code.testing.FullInputTests2026Day10.test_part1",
            ),
        ):
            result = runner.run(unittest.TestSuite([example, full_input]))

        output = stream.getvalue()
        self.assertTrue(result.wasSuccessful())
        self.assertEqual(1, output.count("  Day 10\n"))
        self.assertIn("2026\n  Day 10\n    Example: part1 ... ok", output)
        self.assertIn("    Full input: part1 ... ok", output)

    def test_failed_test_preserves_failure_details(self) -> None:
        def fail() -> None:
            raise AssertionError("example failure")

        case = unittest.FunctionTestCase(fail)
        stream = io.StringIO()
        with patch.object(
            case, "id", return_value="tests.year2026.test_day10.ExampleTests.test_part2"
        ):
            result = HierarchicalRunner(stream=stream, verbosity=2).run(case)

        self.assertFalse(result.wasSuccessful())
        self.assertEqual(1, len(result.failures))
        self.assertIn("    Example: part2 ... FAIL", stream.getvalue())
        self.assertIn("AssertionError: example failure", stream.getvalue())


class TestSelectionTests(unittest.TestCase):
    def test_year_selects_discovery(self) -> None:
        self.assertEqual(
            ["discover", "-s", str(PROJECT_ROOT / "tests" / "year2026")],
            expand_test_selection(["2026"]),
        )

    def test_day_selects_module_and_preserves_options(self) -> None:
        self.assertEqual(
            ["tests.year2026.test_day01", "-k", "part1"],
            expand_test_selection(["2026", "1", "-k", "part1"]),
        )

    def test_invalid_day_is_rejected(self) -> None:
        with self.assertRaisesRegex(SystemExit, "Invalid day"):
            expand_test_selection(["2026", "26"])

    def test_native_unittest_arguments_are_preserved(self) -> None:
        arguments = ["discover", "-s", "tests/year2026"]
        self.assertEqual(arguments, expand_test_selection(arguments))
