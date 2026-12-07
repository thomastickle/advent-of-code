import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from advent_of_code.answers import is_not_implemented, print_answers
from advent_of_code.input import expected_path, input_path, read_expected, read_input
from advent_of_code.testing import full_input_tests, pending


class InputTests(unittest.TestCase):
    def test_paths_respect_environment(self):
        with patch.dict("os.environ", {"AOC_INPUTS_DIR": "fake-inputs"}):
            self.assertEqual(
                input_path(2026, 1), Path("fake-inputs") / "2026" / "day01.txt"
            )
            self.assertEqual(
                expected_path(2026, 1),
                Path("fake-inputs") / "2026" / "day01.expected.json",
            )

    def test_missing_files_and_trimmed_input(self):
        with patch.object(Path, "read_text", side_effect=FileNotFoundError):
            self.assertIsNone(read_input(2026, 1))
            self.assertEqual(read_expected(2026, 1), {})
        with patch.object(Path, "read_text", return_value="data\n"):
            self.assertEqual(read_input(2026, 1), "data")
        with patch.object(Path, "read_text", return_value='{"part1": 0}'):
            self.assertEqual(read_expected(2026, 1), {"part1": 0})
        with patch.object(Path, "read_text", return_value="invalid"):
            with self.assertRaises(json.JSONDecodeError):
                read_expected(2026, 1)


def unfinished(_):
    """Stand in for a part that has not been written yet."""
    raise NotImplementedError("not implemented")


class AnswerTests(unittest.TestCase):
    def test_pending_skips_only_the_standard_stub(self):
        self.assertTrue(is_not_implemented(NotImplementedError("Not Implemented")))
        self.assertFalse(is_not_implemented(ValueError("not implemented")))
        with self.assertRaises(unittest.SkipTest):
            pending(lambda: unfinished("data"))()
        with self.assertRaisesRegex(NotImplementedError, "different"):
            pending(lambda: (_ for _ in ()).throw(NotImplementedError("different")))()

    def test_print_answers(self):
        with patch("advent_of_code.answers.read_input", return_value="data"):
            with redirect_stdout(io.StringIO()) as output:
                print_answers(2026, 1, lambda _: 0, unfinished)
            self.assertEqual(output.getvalue(), "part 1: 0\npart 2: unsolved\n")

    def test_full_input_tests_run_each_part(self):
        calls = []

        def part1(data):
            calls.append(data)
            return 0

        case = full_input_tests(2026, 1, part1, unfinished)
        self.assertIn("2026Day01", case("test_part1").id())
        with (
            patch("advent_of_code.testing.read_input", return_value="data"),
            patch(
                "advent_of_code.testing.read_expected",
                return_value={"part1": 0, "part2": 2},
            ),
        ):
            result = unittest.TestResult()
            unittest.defaultTestLoader.loadTestsFromTestCase(case).run(result)
        self.assertEqual(calls, ["data"])
        self.assertEqual(len(result.skipped), 1)
        self.assertTrue(result.wasSuccessful())

    def test_missing_input_skips_both_parts(self):
        def should_not_run(_):
            self.fail("should not solve")

        case = full_input_tests(2026, 1, should_not_run, should_not_run)
        with (
            patch("advent_of_code.testing.read_input", return_value=None),
            patch("advent_of_code.testing.read_expected", return_value={}),
        ):
            result = unittest.TestResult()
            unittest.defaultTestLoader.loadTestsFromTestCase(case).run(result)
        self.assertEqual(len(result.skipped), 2)


if __name__ == "__main__":
    unittest.main()
