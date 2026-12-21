"""Hierarchical terminal reporting for unittest suites."""

import re
import sys
import unittest
from pathlib import Path


PUZZLE_TEST = re.compile(r"(?:^|\.)year(\d{4})\.test_day(\d{2})\.")
FULL_INPUT_TEST = re.compile(r"\.FullInputTests(\d{4})Day(\d{2})\.")
PROJECT_ROOT = Path(__file__).resolve().parents[2]


def group_for_test(test_id: str) -> tuple[str, str]:
    """Identify a test's year and day, or its tooling module.

    Args:
        test_id: The fully qualified unittest test identifier.

    Returns:
        The two headings under which the test should appear.
    """
    puzzle = PUZZLE_TEST.search(test_id) or FULL_INPUT_TEST.search(test_id)
    if puzzle:
        year, day = puzzle.groups()
        return year, f"Day {day}"

    parts = test_id.split(".")
    module = (parts[-3] if len(parts) >= 3 else parts[0]).removeprefix("test_")
    return "Tooling", module.replace("_", " ").title()


class HierarchicalResult(unittest.TextTestResult):
    """Display test outcomes under their year and day headings."""

    _group: tuple[str, str] | None = None
    _active_test: unittest.TestCase | None = None

    def startTest(self, test: unittest.TestCase) -> None:
        """Write the group headings before starting a test.

        Args:
            test: The test about to run.
        """
        if self.showAll:
            group = group_for_test(test.id())
            if self._group is None or group[0] != self._group[0]:
                self.stream.writeln(f"\n{group[0]}")
            if group != self._group:
                self.stream.writeln(f"  {group[1]}")
            self._group = group
            self._active_test = test
        super().startTest(test)

    def stopTest(self, test: unittest.TestCase) -> None:
        """Finish the test and restore detailed descriptions for summaries.

        Args:
            test: The completed test.
        """
        super().stopTest(test)
        self._active_test = None

    def getDescription(self, test: unittest.TestCase) -> str:
        """Return a compact description while a test is running.

        Args:
            test: The test being described.

        Returns:
            Its indented short name, or the standard detailed description.
        """
        if test is not self._active_test:
            return super().getDescription(test)

        test_id = test.id()
        name = test_id.rsplit(".", 1)[-1].removeprefix("test_").replace("_", " ")
        if FULL_INPUT_TEST.search(test_id):
            name = f"Full input: {name}"
        elif ".ExampleTests." in test_id:
            name = f"Example: {name}"
        return f"    {name}"


class HierarchicalRunner(unittest.TextTestRunner):
    """Run unittest with the hierarchical reporter."""

    def _makeResult(self) -> HierarchicalResult:
        return HierarchicalResult(
            self.stream, self.descriptions, self.verbosity, durations=self.durations
        )


class ProjectTestLoader(unittest.TestLoader):
    """Discover tests using their full project-relative module names."""

    def discover(
        self,
        start_dir: str,
        pattern: str = "test*.py",
        top_level_dir: str | None = None,
    ) -> unittest.TestSuite:
        """Discover test modules with the Python project as the default root.

        Args:
            start_dir: Directory or package from which to discover tests.
            pattern: Test module filename pattern.
            top_level_dir: Optional explicit import root.

        Returns:
            The discovered test suite.
        """
        if start_dir == ".":
            start_dir = str(PROJECT_ROOT / "tests")
        return super().discover(start_dir, pattern, top_level_dir or str(PROJECT_ROOT))


def expand_test_selection(arguments: list[str]) -> list[str]:
    """Translate an optional year and day into standard unittest arguments.

    Args:
        arguments: Command-line arguments without the program name.

    Returns:
        Unittest discovery or test selection arguments.

    Raises:
        SystemExit: If the requested year or day is invalid or unavailable.
    """
    if not arguments or not re.fullmatch(r"[0-9]{4}", arguments[0]):
        return arguments

    year, *remaining = arguments
    year_directory = PROJECT_ROOT / "tests" / f"year{year}"
    if not year_directory.is_dir():
        raise SystemExit(f"No test suite found for year {year}")

    if not remaining or remaining[0].startswith("-"):
        return ["discover", "-s", str(year_directory), *remaining]

    day, *options = remaining
    if not re.fullmatch(r"[0-9]+", day) or not 1 <= int(day) <= 25:
        raise SystemExit(f"Invalid day: {day!r} (expected 1–25)")

    module = f"test_day{int(day):02}"
    if not (year_directory / f"{module}.py").is_file():
        raise SystemExit(f"No test suite found for year {year}, day {int(day)}")
    return [f"tests.year{year}.{module}", *options]


def main() -> None:
    """Run the selected project tests and exit with unittest's result status."""
    sys.path.insert(0, str(PROJECT_ROOT))
    unittest.main(
        module=None,
        argv=[sys.argv[0], *expand_test_selection(sys.argv[1:])],
        verbosity=2,
        testRunner=HierarchicalRunner,
        testLoader=ProjectTestLoader(),
    )
