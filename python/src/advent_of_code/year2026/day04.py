"""Advent of Code 2026, day 4."""

from advent_of_code.answers import print_answers

def repeats_every(barcode: str, period: int) -> bool:
    """Tell whether a repeating pattern of this length could have printed the barcode.

    Positions that are a multiple of `period` apart come from the same instruction,
    so each such group may contain at most one known color. Unknown colors ("?")
    fit any pattern.

    Args:
        barcode: Printed colors, with "?" for a damaged position.
        period: Number of instructions in the repeating pattern.

    Returns:
        True if no group of positions needs two different colors.
    """
    return all(len(set(barcode[offset::period]) - {"?"}) <= 1 for offset in range(period))

def minimum_instructions(barcode: str) -> int:
    """Find the fewest instructions that could have printed the barcode.

    Args:
        barcode: Printed colors, with "?" for a damaged position.

    Returns:
        The length of the shortest repeating pattern that fits the barcode.
    """
    # A period as long as the barcode always fits, so next() always finds one.
    return next(period for period in range(1, len(barcode) + 1) if repeats_every(barcode, period))


def part1(puzzle_input: str) -> int:
    """Total the fewest instructions needed for every barcode.

    Args:
        puzzle_input: Damaged barcodes, one per line.

    Returns:
        The sum of each barcode's minimum instruction count.
    """
    barcodes = puzzle_input.splitlines()
    total_instructions = 0
    for barcode in barcodes:
        total_instructions += minimum_instructions(barcode)
    return total_instructions


def part2(puzzle_input: str) -> int:
    new_input = puzzle_input.replace("\n", "")
    return minimum_instructions(new_input)


if __name__ == "__main__":
    print_answers(2026, 4, part1, part2)
