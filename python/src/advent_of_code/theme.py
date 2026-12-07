"""Festive presentation for the solution runner."""

import os
import sys
from dataclasses import dataclass


@dataclass(frozen=True)
class YearTheme:
    """Names and symbols for solved and unsolved puzzle parts."""

    solved: str
    unsolved: str


THEMES = {2026: YearTheme("🍇", "🍬")}
DEFAULT_THEME = YearTheme("⭐", "🎁 wrapped")


def theme_for(year):
    """Return the theme for a year, or the default festive theme.

    Args:
        year: Advent of Code year.

    Returns:
        The year's theme, or the default when no theme is configured.
    """
    return THEMES.get(year, DEFAULT_THEME)


def color(text, code):
    """Color terminal output when colors are supported and enabled.

    Args:
        text: Text to color.
        code: ANSI color code, such as "32" for green.

    Returns:
        Text with ANSI color sequences, or unchanged text when color is disabled.
    """
    if not sys.stdout.isatty() or "NO_COLOR" in os.environ:
        return text
    return f"\033[{code}m{text}\033[0m"


def banner():
    """Return the runner's Christmas tree and title."""
    rows = (
        "       ★",
        "      /●\\",
        "     /_●_\\",
        "    /●___●\\",
        "   /__●_●__\\",
        "  /●___●___●\\",
        " /__●_____●__\\",
        "      |||",
    )
    ornaments = iter(("31", "33", "36", "35") * 4)
    tree = "\n".join(
        "".join(
            color(
                character,
                next(ornaments)
                if character == "●"
                else "33"
                if character in "★|"
                else "32",
            )
            for character in row
        )
        for row in rows
    )
    title = color("❄  Advent of Code · Python  ❄", "36")
    return f"\n{tree}\n   🎁  🎁  🎁\n\n{title}\n"
