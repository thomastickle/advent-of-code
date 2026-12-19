# Advent of Code

My [Advent of Code](https://adventofcode.com) solutions, grouped by language. I often use AoC as a trial run for a new language.

Each language lives in its own top-level directory (`go/`, `rust/`, `kotlin/`, ...), with its own README for building and running it.

## Download puzzle inputs

The downloaders retrieve your personal puzzle inputs from Advent of Code. They discover released days for the
selected year and save missing files in `inputs/YYYY/dayNN.txt`. Existing files are skipped.

On Linux or macOS, use the shell script (requires `curl`):

```sh
./bin/download-inputs.sh
./bin/download-inputs.sh --year 2026
./bin/download-inputs.sh --year 2026 --day 5
```

On Windows, use Windows PowerShell 5.1 or PowerShell 7:

```powershell
.\bin\download-inputs.ps1
.\bin\download-inputs.ps1 -Year 2026
.\bin\download-inputs.ps1 -Year 2026 -Day 5
```

PowerShell 7 also runs the script on Linux and macOS. Omit the year to choose it from an interactive menu.

### Authentication

1. Log in to [Advent of Code](https://adventofcode.com/) with your usual account.
2. Open your browser's developer tools, find the cookies for `https://adventofcode.com` under Application or
   Storage, and copy the value of the cookie named `session`.
3. Run either downloader and paste the cookie when prompted. Both the raw value and the format
   `session=YOUR_COOKIE_VALUE` are accepted. The prompt hides the cookie.

For unattended use, supply the cookie through the `AOC_SESSION` environment variable. Treat it as a password.
The downloaders do not save the cookie. If your session expires, log in again and copy the new value.

By default, inputs are saved relative to the repository, even when the script is launched from another directory.
Set `AOC_INPUTS_DIR` to use a different location. Requests are spaced two seconds apart, and the downloader
stops on an HTTP or download failure. Rerun it after resolving the problem to retrieve any remaining days.

### Testing the downloaders

Run `python3 bin/tests/test_download_inputs.py` on Linux with `curl` and PowerShell 7 installed. The tests
use a local HTTP server and temporary directories containing fake data. Python is only required for this test suite.

## History

This repository is a collapse of earlier work. It started life as the Go repo for Advent of Code 2023, and the Rust solutions that used to live in [`advent-of-code-rs`](https://github.com/thomastickle/advent-of-code-rs) were folded in alongside it. Each language was brought over with its full history, with the original authors, dates and commit messages preserved, and merged into `master` (so commit hashes differ from the old repos). The `go` and `rust` branches are kept as the per-language histories.

New languages are developed on their own branch first, such as `typescript`, and merged here when they are ready.

| Language | Year(s) | Branch |
|---|---|---|
| Go | 2023 | `go` |
| Rust | 2025 | `rust` |

## License

[MIT](LICENSE)
