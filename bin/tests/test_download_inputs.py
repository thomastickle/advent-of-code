"""Exercise both downloader entry points using fake HTTP responses and scratch inputs."""

import os
from typing import Any
from pathlib import Path
import subprocess
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

BIN = Path(__file__).resolve().parents[1]
COMMANDS = (
    ("shell", [str(BIN / "download-inputs.sh")], "--year", "--day"),
    ("PowerShell", ["pwsh", "-NoProfile", "-File", str(BIN / "download-inputs.ps1")], "-Year", "-Day"),
)
INPUT = b"abc\r\n\nxyz\n"


class MockAdventOfCode(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        """Serve a fake calendar or puzzle input for an authorized session."""
        self.server.requests.append(self.path)
        if self.path == "/2026":
            days = [1, 2, 12] if self.server.short_calendar else list(range(1, 26))
            links = "".join(f'<a href="/2026/day/{day}">Day</a>' for day in days)
            self.respond(200, "text/html", links.encode())
        elif self.path.endswith("/input"):
            if self.headers.get("Cookie") != self.server.expected_cookie:
                self.respond(400, "text/plain", b"Puzzle inputs differ by user. Please log in.")
                return
            self.respond(*self.server.input_response)
        else:
            self.respond(404, "text/plain", b"Missing")

    def respond(self, status: int, content_type: str, body: bytes) -> None:
        """Send a mock HTTP response.

        Args:
            status: HTTP status code.
            content_type: Response media type.
            body: Raw bytes to send to the downloader.
        """
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args: Any) -> None:
        """Suppress the mock server request log."""
        pass


class DownloadInputsTests(unittest.TestCase):
    def setUp(self) -> None:
        """Start a mock server and register its cleanup."""
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), MockAdventOfCode)
        self.server.short_calendar = True
        self.server.input_response = (200, "text/plain", INPUT)
        self.server.requests = []
        self.server.expected_cookie = "session=valid"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.thread.join)
        self.addCleanup(self.server.shutdown)

    def run_downloader(
        self,
        implementation: tuple[str, list[str], str, str],
        directory: Path | str,
        *args: str,
        session: str = "valid",
        menu: str | None = None,
    ) -> subprocess.CompletedProcess[str]:
        """Run a downloader against the local test server.

        Args:
            implementation: Name, executable command, and year/day flags.
            directory: Scratch input directory owned by the caller.
            *args: Additional command-line arguments.
            session: Fake session cookie.
            menu: Optional text to provide to the interactive menu.

        Returns:
            Completed subprocess with captured output and exit status.
        """
        _, command, _, _ = implementation
        environment = dict(
            os.environ,
            AOC_INPUTS_DIR=str(directory),
            AOC_TEST_BASE_URL=f"http://127.0.0.1:{self.server.server_port}",
            AOC_SESSION=session,
        )
        return subprocess.run(
            [*command, *args], env=environment, input=menu,
            capture_output=True, text=True, timeout=45,
        )

    def test_downloads_released_days_and_preserves_existing_input(self) -> None:
        """Download only missing released inputs and preserve exact bytes."""
        for implementation in COMMANDS:
            with self.subTest(implementation=implementation[0]), tempfile.TemporaryDirectory() as scratch:
                directory = Path(scratch)
                year = directory / "2026"
                year.mkdir()
                existing = year / "day02.txt"
                existing.write_bytes(b"keep")
                self.server.requests.clear()
                result = self.run_downloader(implementation, directory, implementation[2], "2026")
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual(existing.read_bytes(), b"keep")
                self.assertEqual((year / "day01.txt").read_bytes(), INPUT)
                self.assertEqual((year / "day12.txt").read_bytes(), INPUT)
                self.assertEqual(self.server.requests, ["/2026", "/2026/day/1/input", "/2026/day/12/input"])
                self.server.requests.clear()
                result = self.run_downloader(implementation, directory, implementation[2], "2026")
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual(self.server.requests, ["/2026"])

    def test_selects_year_interactively_and_supports_day_25(self) -> None:
        """Select a year interactively and retrieve a single late-event day."""
        self.server.short_calendar = False
        for implementation in COMMANDS:
            with self.subTest(implementation=implementation[0]), tempfile.TemporaryDirectory() as scratch:
                result = self.run_downloader(implementation, scratch, implementation[3], "25", menu="2026\n")
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual((Path(scratch) / "2026/day25.txt").read_bytes(), INPUT)

    def test_accepts_raw_cookie_and_cookie_with_session_prefix(self) -> None:
        """Normalize both cookie formats without changing the token."""
        token = "valid.token-1_test"
        self.server.expected_cookie = f"session={token}"
        for implementation in COMMANDS:
            for cookie in (token, f"session={token}"):
                with self.subTest(implementation=implementation[0], cookie=cookie), tempfile.TemporaryDirectory() as scratch:
                    self.server.requests.clear()
                    result = self.run_downloader(
                        implementation, scratch, implementation[2], "2026", implementation[3], "1", session=cookie
                    )
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    self.assertEqual(self.server.requests, ["/2026", "/2026/day/1/input"])
                    self.assertEqual((Path(scratch) / "2026/day01.txt").read_bytes(), INPUT)

    def test_rejects_invalid_session_before_creating_files(self) -> None:
        """Reject unauthenticated requests without creating output."""
        for implementation in COMMANDS:
            with self.subTest(implementation=implementation[0]), tempfile.TemporaryDirectory() as scratch:
                result = self.run_downloader(implementation, scratch, implementation[2], "2026", session="invalid")
                self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn("Authentication failed", result.stdout + result.stderr)
                self.assertEqual(list(Path(scratch).iterdir()), [])

    def test_rejects_unreleased_day(self) -> None:
        """Reject a day absent from the calendar."""
        for implementation in COMMANDS:
            with self.subTest(implementation=implementation[0]), tempfile.TemporaryDirectory() as scratch:
                result = self.run_downloader(implementation, scratch, implementation[2], "2026", implementation[3], "25")
                self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual(list(Path(scratch).iterdir()), [])

    def test_does_not_save_failed_or_unexpected_responses(self) -> None:
        """Stop on invalid responses and leave no partial files."""
        for response in [(429, "text/plain", b"Rate limited"), (200, "text/html", b"Login"), (200, "text/plain", b"")]:
            self.server.input_response = response
            for implementation in COMMANDS:
                with self.subTest(implementation=implementation[0], response=response), tempfile.TemporaryDirectory() as scratch:
                    self.server.requests.clear()
                    result = self.run_downloader(implementation, scratch, implementation[2], "2026")
                    self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
                    self.assertEqual(list(Path(scratch).rglob("*.txt")), [], result.stdout + result.stderr)
                    self.assertEqual(list(Path(scratch).iterdir()), [], result.stdout + result.stderr)
                    self.assertEqual(self.server.requests, ["/2026", "/2026/day/1/input"])


if __name__ == "__main__":
    unittest.main()
