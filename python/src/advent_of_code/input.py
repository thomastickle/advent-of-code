"""Read private puzzle inputs and recorded answers."""

import json
import os
from pathlib import Path


def input_path(year: int, day: int) -> Path:
    root = Path(
        os.environ.get("AOC_INPUTS_DIR", Path(__file__).resolve().parents[3] / "inputs")
    )
    return root / str(year) / f"day{day:02}.txt"


def read_input(year: int, day: int) -> str | None:
    try:
        return input_path(year, day).read_text(encoding="utf-8").rstrip()
    except FileNotFoundError:
        return None


def expected_path(year: int, day: int) -> Path:
    return input_path(year, day).with_suffix(".expected.json")


def read_expected(year: int, day: int) -> dict:
    try:
        return json.loads(expected_path(year, day).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
