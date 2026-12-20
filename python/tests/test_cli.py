import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import advent_of_code
from advent_of_code import cli
from advent_of_code import menu


class CliTests(unittest.TestCase):
    def setUp(self):
        self.day = cli.Day(2015, 1, Path("day01.py"))
        no_recorded_answers = patch.object(cli, "read_expected", return_value={})
        no_recorded_answers.start()
        self.addCleanup(no_recorded_answers.stop)

    def test_discovery_only_finds_matching_files_in_order(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as directory:
            root = Path(directory)
            for name in (
                "year2020/day02.py",
                "year2015/day01.py",
                "year2015/wrong.py",
                "year2015/day05.txt",
                "year2015/day06/day06.py",
                "2015/day04.py",
            ):
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.touch()
            self.assertEqual(
                [(2015, 1), (2020, 2)],
                [(entry.year, entry.day) for entry in cli.discover(root)],
            )

    def test_arguments_and_validation(self):
        self.assertEqual((2015, 1, 2), cli.parse_selection(["2015", "1", "2"]))
        self.assertEqual(
            (2020, "all", None), cli.parse_selection(["--year=2020", "--day", "all"])
        )
        self.assertEqual(
            (2020, 1, None), cli.parse_selection(["2015", "1", "--year=2020"])
        )
        self.assertEqual((2015, 2, None), cli.parse_selection(["2015", "--day=2", "1"]))
        for args in (
            ["2014"],
            ["2015", "26"],
            ["2015", "1", "3"],
            ["1", "2", "3", "4"],
        ):
            with self.subTest(args=args), self.assertRaises(cli.UsageError):
                cli.parse_selection(args)

    def test_selection_all_and_interactive(self):
        entries = [self.day, cli.Day(2020, 2, Path("day02.py"))]
        self.assertEqual((entries, [1, 2]), cli.choose(entries, ("all", None, None)))
        with (
            patch("builtins.input", side_effect=["2015", "1", "2"]),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            self.assertEqual(([self.day], [2]), cli.choose(entries, (None, None, None)))
        with self.assertRaises(cli.UsageError):
            cli.choose(entries, (2015, 2, 1))

    def test_arrow_menu_selects_and_cancels(self):
        with (
            patch.object(menu, "keyboard", return_value=contextlib.nullcontext()),
            patch.object(menu, "read_key", side_effect=["down", "\r"]),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            self.assertEqual(1, menu.select_choice("Part", ["all", 1, 2]))
        with (
            patch.object(menu, "keyboard", return_value=contextlib.nullcontext()),
            patch.object(menu, "read_key", return_value="q"),
            contextlib.redirect_stdout(io.StringIO()) as output,
        ):
            self.assertIsNone(menu.select_choice("Part", [1, 2]))
        self.assertIn("\x1b[?25h", output.getvalue())

    @patch.dict("os.environ", {"NO_COLOR": "1"})
    def test_year_theme_and_outcomes(self) -> None:
        """Check plain outcome text independently of terminal color settings."""
        self.assertEqual(
            "🍇 42",
            cli.format_outcome(cli.PartResult("42", 1, correct=True), 2026).rstrip()
        )
        self.assertEqual(
            "🍬",
            cli.format_outcome(cli.PartResult(cli.Wrapped("wrapped")), 2026).rstrip(),
        )
        self.assertEqual(
            "⭐ 42",
            cli.format_outcome(cli.PartResult("42", 1, correct=True), 2015).rstrip()
        )
        self.assertEqual(
            "🍇 wrapped",
            cli.format_outcome(cli.PartResult("wrapped", 1, correct=True), 2026).rstrip(),
        )
        self.assertEqual(
            "❌ 41",
            cli.format_outcome(cli.PartResult("41", 1, correct=False), 2026).rstrip(),
        )
        self.assertIn(
            "no input", cli.format_outcome(cli.PartResult("no input yet"), 2026)
        )
        self.assertIn(
            "error: bad",
            cli.format_outcome(cli.PartResult("error: bad", failed=True), 2026),
        )

    @patch.dict("os.environ", {"NO_COLOR": "1"})
    def test_day_line_shows_stars_and_times_in_columns(self) -> None:
        results = [cli.PartResult("42", 1.25, correct=True), cli.PartResult("7", 0.5)]
        columns = cli.format_day(
            cli.Day(2026, 1, Path("day01.py")), [1, 2], results
        ).split(" │ ")
        self.assertEqual(["[★ ·]", "Day 01"], columns[:2])
        self.assertEqual(
            [
                ["Part", "1:", "🍇", "42", "1.25", "ms"],
                ["Part", "2:", "📜", "7", "0.50", "ms"],
                ["total", "1.75", "ms"],
            ],
            [column.split() for column in columns[2:]],
        )

    def test_durations_use_readable_units(self):
        """Show longer durations in seconds, minutes, or hours."""
        examples = [
            (1.25, "1.25 ms"),
            (1000, "1.00 s"),
            (302369.63, "5m 02.37s"),
            (3723450, "1h 02m 03.45s"),
            (59999.9, "1m 00.00s"),
        ]
        for elapsed, expected in examples:
            with self.subTest(elapsed=elapsed):
                formatted = cli.format_milliseconds(elapsed)
                self.assertEqual(expected, formatted.strip())
                self.assertEqual(15, len(formatted))
        self.assertEqual(" " * 15, cli.format_milliseconds(None))

    @patch.dict("os.environ", {"NO_COLOR": "1"})
    def test_day_columns_line_up_between_rows(self):
        short = cli.format_day(
            self.day, [1, 2], [cli.PartResult("1", 1.0), cli.PartResult("2", 2.0)]
        )
        long = cli.format_day(
            self.day,
            [1, 2],
            [cli.PartResult("123456", 302369.63), cli.PartResult(cli.Wrapped("wrapped"))],
        )
        self.assertEqual(
            [index for index, character in enumerate(long) if character == "│"],
            [index for index, character in enumerate(short) if character == "│"],
        )

    def test_answers_are_checked_against_recorded_answers(self):
        module = SimpleNamespace(
            part1=Mock(return_value=42), part2=Mock(return_value=8)
        )
        with (
            patch.object(cli, "load_day", return_value=module),
            patch.object(cli, "read_input", return_value="fake"),
            patch.object(cli, "read_expected", return_value={"part1": 42, "part2": 7}),
        ):
            self.assertEqual(
                [True, False],
                [result.correct for result in cli.run_day(self.day, [1, 2])],
            )
        with (
            patch.object(cli, "load_day", return_value=module),
            patch.object(cli, "read_input", return_value="fake"),
        ):
            self.assertEqual(
                [None, None],
                [result.correct for result in cli.run_day(self.day, [1, 2])],
            )

    def test_each_part_runs_separately_with_its_own_timing(self):
        part1 = Mock(return_value=42)
        part2 = Mock(side_effect=NotImplementedError("not implemented"))
        with (
            patch.object(
                cli, "load_day", return_value=SimpleNamespace(part1=part1, part2=part2)
            ),
            patch.object(cli, "read_input", return_value="fake"),
        ):
            results = cli.run_day(self.day, [1, 2])
        self.assertEqual(["42", "wrapped"], [result.outcome for result in results])
        self.assertIsNotNone(results[0].elapsed)
        self.assertIsNone(results[1].elapsed)
        self.assertFalse(any(result.failed for result in results))
        part1.assert_called_once_with("fake")
        part2.assert_called_once_with("fake")

    def test_only_requested_part_runs(self):
        part1 = Mock(return_value=1)
        part2 = Mock(return_value=2)
        with (
            patch.object(
                cli, "load_day", return_value=SimpleNamespace(part1=part1, part2=part2)
            ),
            patch.object(cli, "read_input", return_value="fake"),
        ):
            results = cli.run_day(self.day, [2])
        self.assertEqual(["2"], [result.outcome for result in results])
        part1.assert_not_called()

    def test_one_part_failing_does_not_hide_the_other(self):
        module = SimpleNamespace(
            part1=Mock(side_effect=ValueError("bad")), part2=Mock(return_value=7)
        )
        with (
            patch.object(cli, "load_day", return_value=module),
            patch.object(cli, "read_input", return_value="fake"),
        ):
            first, second = cli.run_day(self.day, [1, 2])
        self.assertEqual(("error: bad", True), (first.outcome, first.failed))
        self.assertEqual(("7", False), (second.outcome, second.failed))

    def test_day_25_part_2_is_a_free_star_without_a_solver(self):
        with (
            patch.object(
                cli,
                "load_day",
                return_value=SimpleNamespace(part1=Mock(return_value=1)),
            ),
            patch.object(cli, "read_input", return_value="fake"),
        ):
            results = cli.run_day(cli.Day(2015, 25, Path("day25.py")), [1, 2])
        self.assertEqual(["1", "free star"], [result.outcome for result in results])
        self.assertIsInstance(results[1].outcome, cli.FreeStar)

    def test_missing_part_function_is_an_error(self):
        with (
            patch.object(
                cli,
                "load_day",
                return_value=SimpleNamespace(part1=Mock(return_value=1)),
            ),
            patch.object(cli, "read_input", return_value="fake"),
        ):
            result = cli.run_day(self.day, [2])[0]
        self.assertTrue(result.failed)
        self.assertIn("part2()", result.outcome)

    def test_load_discovered_module(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as directory:
            root = Path(directory)
            path = root / "year2099" / "day01.py"
            path.parent.mkdir(parents=True)
            path.write_text(
                "def part1(data):\n    return len(data)\n\n\n"
                "def part2(data):\n    return 2\n",
                encoding="utf-8",
            )
            try:
                with (
                    patch.object(advent_of_code, "__path__", [str(root)]),
                    patch.object(cli, "read_input", return_value="fake"),
                ):
                    result = cli.run_day(cli.discover(root)[0], [1, 2])
                self.assertEqual(["4", "2"], [part.outcome for part in result])
                self.assertFalse(any(part.failed for part in result))
            finally:
                for name in (
                    "advent_of_code.year2099.day01",
                    "advent_of_code.year2099",
                ):
                    sys.modules.pop(name, None)

    def test_missing_input_and_errors(self):
        part1 = Mock()
        with (
            patch.object(cli, "load_day", return_value=SimpleNamespace(part1=part1)),
            patch.object(cli, "read_input", return_value=None),
            patch.object(cli, "input_path", return_value=Path("fake.txt")),
        ):
            result = cli.run_day(self.day, [1])[0]
        self.assertIn("fake.txt", result.outcome)
        self.assertIsNone(result.elapsed)
        self.assertFalse(result.failed)
        part1.assert_not_called()
        with patch.object(cli, "load_day", side_effect=ValueError("broken")):
            result = cli.run_day(self.day, [1])[0]
        self.assertEqual(("error: broken", True), (result.outcome, result.failed))
        unfinished = Mock(side_effect=NotImplementedError("not implemented"))
        with (
            patch.object(
                cli,
                "load_day",
                return_value=SimpleNamespace(part1=unfinished, part2=unfinished),
            ),
            patch.object(cli, "read_input", return_value="fake"),
        ):
            self.assertEqual(
                ["wrapped", "wrapped"],
                [result.outcome for result in cli.run_day(self.day, [1, 2])],
            )
        with (
            patch.object(
                cli,
                "load_day",
                return_value=SimpleNamespace(
                    part1=Mock(
                        side_effect=NotImplementedError(
                            "feature not implemented correctly"
                        )
                    )
                ),
            ),
            patch.object(cli, "read_input", return_value="fake"),
        ):
            self.assertTrue(cli.run_day(self.day, [1])[0].failed)

    def test_main_reports_failure_and_continues(self):
        entries = [self.day, cli.Day(2015, 2, Path("day02.py"))]
        with (
            patch.object(cli, "discover", return_value=entries),
            patch.object(
                cli,
                "run_day",
                side_effect=[
                    [cli.PartResult("error: bad", failed=True)],
                    [cli.PartResult("42", 1.0)],
                ],
            ),
            contextlib.redirect_stdout(io.StringIO()) as output,
        ):
            self.assertEqual(1, cli.main(["2015", "all", "1"]))
        self.assertIn("error: bad", output.getvalue())
        self.assertIn("42", output.getvalue())
        self.assertIn("ms", output.getvalue())


if __name__ == "__main__":
    unittest.main()
