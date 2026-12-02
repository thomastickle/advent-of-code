"""Interactive, keyboard-friendly selection for the Advent of Code runner."""

import os
import sys
from contextlib import contextmanager


@contextmanager
def keyboard():
    """Read individual keys, restoring the terminal when the menu closes."""
    if os.name == "nt":
        yield
        return

    import termios
    import tty

    descriptor = sys.stdin.fileno()
    settings = termios.tcgetattr(descriptor)
    try:
        tty.setcbreak(descriptor)
        yield
    finally:
        termios.tcsetattr(descriptor, termios.TCSADRAIN, settings)


def read_key():
    """Return a menu key on Windows or a POSIX terminal."""
    if os.name == "nt":
        import msvcrt

        key = msvcrt.getwch()
        if key in ("\x00", "\xe0"):
            return {"H": "up", "P": "down"}.get(msvcrt.getwch(), "")
        return key

    key = sys.stdin.read(1)
    if key == "\x1b":
        import select

        if select.select([sys.stdin], [], [], 0.05)[0]:
            suffix = sys.stdin.read(2)
            return {"[A": "up", "[B": "down"}.get(suffix, "")
    return key


def select_choice(title, options):
    """Choose an option using arrows or j/k.

    Args:
        title: Prompt displayed above the menu.
        options: Nonempty sequence of values to display and select.

    Returns:
        The selected value, or None if the user cancels.
    """
    index = 0
    height = len(options) + 1
    print("\x1b[?25l", end="", flush=True)
    try:
        with keyboard():
            while True:
                print(f"🎄 {title}  (↑/↓ or j/k, Enter; q to quit)")
                for position, option in enumerate(options):
                    marker = "❯" if position == index else " "
                    print(f"  {marker} {option}")
                key = read_key()
                print(f"\x1b[{height}A\x1b[J", end="", flush=True)
                if key in ("up", "k"):
                    index = (index - 1) % len(options)
                elif key in ("down", "j"):
                    index = (index + 1) % len(options)
                elif key in ("\r", "\n"):
                    print(f"✔ {title} {options[index]}")
                    return options[index]
                elif key in ("q", "\x1b", "\x03", "\x04", ""):
                    return None
    finally:
        print("\x1b[?25h", end="", flush=True)
