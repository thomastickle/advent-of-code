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

    def test_discovery_only_finds_matching_files_in_order(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as directory:
            root = Path(directory)
            for name in ("year2020/day02/day02.py", "year2015/day01/day01.py",
                         "year2015/day03/wrong.py", "2015/day04/day04.py"):
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.touch()
            self.assertEqual([(entry.year, entry.day) for entry in cli.discover(root)],
                             [(2015, 1), (2020, 2)])

    def test_arguments_and_validation(self):
        self.assertEqual(cli.parse_selection(["2015", "1", "2"]), (2015, 1, 2))
        self.assertEqual(cli.parse_selection(["--year=2020", "--day", "all"]), (2020, "all", None))
        self.assertEqual(cli.parse_selection(["2015", "1", "--year=2020"]), (2020, 1, None))
        self.assertEqual(cli.parse_selection(["2015", "--day=2", "1"]), (2015, 2, None))
        for args in (["2014"], ["2015", "26"], ["2015", "1", "3"], ["1", "2", "3", "4"]):
            with self.subTest(args=args), self.assertRaises(cli.UsageError):
                cli.parse_selection(args)

    def test_selection_all_and_interactive(self):
        entries = [self.day, cli.Day(2020, 2, Path("day02.py"))]
        self.assertEqual(cli.choose(entries, ("all", None, None)), (entries, [1, 2]))
        with patch("builtins.input", side_effect=["2015", "1", "2"]), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(cli.choose(entries, (None, None, None)), ([self.day], [2]))
        with self.assertRaises(cli.UsageError):
            cli.choose(entries, (2015, 2, 1))

    def test_arrow_menu_selects_and_cancels(self):
        with patch.object(menu, "keyboard", return_value=contextlib.nullcontext()), \
             patch.object(menu, "read_key", side_effect=["down", "\r"]), \
             contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(menu.select_choice("Part", ["all", 1, 2]), 1)
        with patch.object(menu, "keyboard", return_value=contextlib.nullcontext()), \
             patch.object(menu, "read_key", return_value="q"), \
             contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertIsNone(menu.select_choice("Part", [1, 2]))
        self.assertIn("\x1b[?25h", output.getvalue())

    @patch.dict("os.environ", {"NO_COLOR": "1"})
    def test_year_theme_and_outcomes(self):
        """Check plain outcome text independently of terminal color settings."""
        self.assertEqual("🍇 42", cli.format_outcome("42", 2026, False, 1))
        self.assertIn("gumdrop", cli.format_outcome(cli.Wrapped("wrapped"), 2026, False, None))
        self.assertEqual("⭐ 42", cli.format_outcome("42", 2015, False, 1))
        self.assertEqual("🍇 wrapped", cli.format_outcome("wrapped", 2026, False, 1))
        self.assertIn("no input", cli.format_outcome("no input yet", 2026, False, None))
        self.assertIn("error: bad", cli.format_outcome("error: bad", 2026, True, None))

    def test_solver_runs_once_and_reports_unsolved_and_timing(self):
        solve = Mock(return_value=(42, cli.UNSOLVED))
        with patch.object(cli, "load_day", return_value=SimpleNamespace(solve=solve)), \
             patch.object(cli, "read_input", return_value="fake"):
            outcomes, elapsed, failed = cli.run_day(self.day, [1, 2])
        self.assertEqual(outcomes, ["42", "wrapped"])
        self.assertIsNotNone(elapsed)
        self.assertFalse(failed)
        solve.assert_called_once_with("fake")

    def test_load_discovered_module(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as directory:
            root = Path(directory)
            path = root / "year2099" / "day01" / "day01.py"
            path.parent.mkdir(parents=True)
            path.write_text("def solve(data):\n    return (len(data), 2)\n", encoding="utf-8")
            try:
                with patch.object(advent_of_code, "__path__", [str(root)]), \
                     patch.object(cli, "read_input", return_value="fake"):
                    result = cli.run_day(cli.discover(root)[0], [1, 2])
                self.assertEqual(result[0], ["4", "2"])
                self.assertFalse(result[2])
            finally:
                for name in ("advent_of_code.year2099.day01.day01", "advent_of_code.year2099.day01",
                             "advent_of_code.year2099"):
                    sys.modules.pop(name, None)

    def test_missing_input_and_errors(self):
        solve = Mock()
        with patch.object(cli, "load_day", return_value=SimpleNamespace(solve=solve)), \
             patch.object(cli, "read_input", return_value=None), \
             patch.object(cli, "input_path", return_value=Path("fake.txt")):
            outcomes, elapsed, failed = cli.run_day(self.day, [1])
        self.assertIn("fake.txt", outcomes[0])
        self.assertIsNone(elapsed)
        self.assertFalse(failed)
        solve.assert_not_called()
        with patch.object(cli, "load_day", side_effect=ValueError("broken")):
            self.assertEqual(cli.run_day(self.day, [1])[0], ["error: broken"])
            self.assertTrue(cli.run_day(self.day, [1])[2])
        with patch.object(cli, "load_day", return_value=SimpleNamespace(solve=Mock(side_effect=NotImplementedError("not implemented")))), \
             patch.object(cli, "read_input", return_value="fake"):
            self.assertEqual(cli.run_day(self.day, [1, 2])[0], ["wrapped", "wrapped"])
        with patch.object(cli, "load_day", side_effect=ValueError("feature not implemented correctly")):
            self.assertTrue(cli.run_day(self.day, [1])[2])

    def test_main_reports_failure_and_continues(self):
        entries = [self.day, cli.Day(2015, 2, Path("day02.py"))]
        with patch.object(cli, "discover", return_value=entries), \
             patch.object(cli, "run_day", side_effect=[(["error: bad"], None, True), (["42"], 1.0, False)]), \
             contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(cli.main(["2015", "all", "1"]), 1)
        self.assertIn("error: bad", output.getvalue())
        self.assertIn("42", output.getvalue())
        self.assertIn("ms", output.getvalue())


if __name__ == "__main__":
    unittest.main()
