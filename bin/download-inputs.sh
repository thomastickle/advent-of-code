#!/bin/sh
#
# Download personal Advent of Code inputs for released puzzles (requires curl).
#
# Usage:
#   ./bin/download-inputs.sh                  Choose a year interactively
#   ./bin/download-inputs.sh --year 2026      Download a whole year
#   ./bin/download-inputs.sh --year 2026 --day 5
#   ./bin/download-inputs.sh --help
#
# Authentication: paste the Advent of Code session cookie when prompted,
# or set AOC_SESSION. Both the raw value and session=value are accepted.
# Output: inputs/YYYY/dayNN.txt, relative to the repository. Existing files
# are skipped. AOC_INPUTS_DIR can override the output directory.
#
# See docs/download-inputs.md for setup and authentication instructions.

set -eu

usage() {
    echo "Usage: $0 [--year YYYY] [--day D]"
}

fail() {
    echo "$*" >&2
    exit 1
}

# Command-line arguments and interactive year selection.
year=
day=
while [ "$#" -gt 0 ]; do
    case "$1" in
        --year) [ "$#" -ge 2 ] || fail "Missing year."; year=$2; shift 2 ;;
        --day) [ "$#" -ge 2 ] || fail "Missing day."; day=$2; shift 2 ;;
        --help|-h) usage; exit 0 ;;
        *) usage >&2; fail "Unknown argument: $1" ;;
    esac
done

current_year=$(date +%Y)
if [ -z "$year" ]; then
    echo "Select an Advent of Code year:"
    menu_year=$current_year
    while [ "$menu_year" -ge 2015 ]; do
        echo "  $menu_year"
        menu_year=$((menu_year - 1))
    done
    printf 'Year: '
    read -r year || fail "No year selected."
fi
case "$year" in [0-9][0-9][0-9][0-9]) ;; *) fail "Invalid year: $year" ;; esac
[ "$year" -ge 2015 ] && [ "$year" -le "$current_year" ] || fail "Year is out of range."
if [ -n "$day" ]; then
    case "$day" in [1-9]|0[1-9]|1[0-9]|2[0-5]) ;; *) fail "Invalid day: $day" ;; esac
    day=${day#0}
fi

# Resolve the repository-relative output directory from the script location.
script_dir=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
inputs_dir=${AOC_INPUTS_DIR:-"$script_dir/../inputs"}
# Test fixtures may use a local HTTP server. Restrict the cookie to these hosts.
base_url=${AOC_TEST_BASE_URL:-https://adventofcode.com}
case "$base_url" in
    https://adventofcode.com|http://127.0.0.1:[0-9]*) ;;
    *) fail "Invalid Advent of Code server." ;;
esac
case "$base_url" in
    http://*) [ "${base_url#http://127.0.0.1:}" = "$(printf '%s' "${base_url#http://127.0.0.1:}" | tr -cd '0-9')" ] || fail "Invalid test server." ;;
esac

temp_dir=$(mktemp -d)
terminal_settings=
pending_dir=
# Restore a hidden terminal prompt and remove partial downloads on exit.
cleanup() {
    if [ -n "$terminal_settings" ]; then stty "$terminal_settings" </dev/tty; fi
    if [ -n "$pending_dir" ]; then rm -rf -- "$pending_dir"; fi
    rm -rf -- "$temp_dir"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM HUP

# Read the session securely, accepting either supported cookie format.
session=${AOC_SESSION:-}
if [ -z "$session" ]; then
    terminal_settings=$(stty -g </dev/tty) || fail "Set AOC_SESSION in a non-interactive shell."
    printf 'Advent of Code session cookie: ' >/dev/tty
    stty -echo </dev/tty
    read -r session </dev/tty || fail "No session cookie provided."
    stty "$terminal_settings" </dev/tty
    terminal_settings=
    printf '\n' >/dev/tty
fi
session=${session#session=}
case "$session" in ''|*[!a-zA-Z0-9._~%+=/-]*) fail "Invalid session cookie. Paste the value or session=value." ;; esac

# Fetch a URL into the supplied file. Return failure for HTTP or transport
# errors and expose the response status and content type through metadata.
request() {
    url=$1
    output=$2
    # Pass the cookie over standard input so it is absent from curl arguments.
    metadata=$(printf 'cookie = "session=%s"\n' "$session" |
        curl -q --config - --silent --show-error --max-time 30 \
            --user-agent 'advent-of-code-input-downloader/1.0 (+https://github.com/thomastickle/advent-of-code)' \
            --output "$output" --write-out '%{http_code} %{content_type}' "$url") || return 1
    case "$metadata" in
        '200 '*) return 0 ;;
        '401 '*|'403 '*)
            echo "Authentication failed (HTTP ${metadata%% *}). Check your session cookie." >&2
            return 1 ;;
        '400 '*)
            if grep -qi 'please log in' "$output"; then
                echo "Authentication failed (HTTP 400). Check your session cookie." >&2
                return 1
            fi ;;
    esac
    echo "HTTP ${metadata%% *} requesting $url" >&2
    return 1
}

# Read the calendar to discover released days and validate an optional day.
# Set days to the sorted list of days to download.
discover_days() {
    request "$base_url/$year" "$temp_dir/calendar" || fail "Could not retrieve calendar."
    days=$(grep -o "href=\"/$year/day/[0-9][0-9]*\"" "$temp_dir/calendar" |
        sed 's/.*day\///; s/"//' | sort -nu)
    [ -n "$days" ] || fail "No released puzzles found for $year."
    if [ -n "$day" ]; then
        printf '%s\n' "$days" | grep -qx "$day" || fail "Day $day is not available."
        days=$day
    fi
}

discover_days

# Download sequentially, skipping any input which already exists.
downloaded=0
skipped=0
failed=0
for puzzle_day in $days; do
    filename=$(printf 'day%02d.txt' "$puzzle_day")
    destination="$inputs_dir/$year/$filename"
    if [ -e "$destination" ] || [ -L "$destination" ]; then
        echo "$filename  Skipped (already exists)"
        skipped=$((skipped + 1))
        continue
    fi
    # Leave time between requests to limit load on Advent of Code.
    sleep 2
    if ! request "$base_url/$year/day/$puzzle_day/input" "$temp_dir/input" ||
        ! [ -s "$temp_dir/input" ] || ! case "$metadata" in '200 text/plain'*) true ;; *) false ;; esac; then
        echo "$filename  Failed" >&2
        failed=$((failed + 1))
        break
    fi
    # Stage the validated input on the destination filesystem. A hard link
    # publishes it without replacing a file created by another run.
    mkdir -p -- "$inputs_dir/$year"
    pending_dir=$(mktemp -d "$inputs_dir/$year/.day-input.XXXXXXXX")
    pending_file="$pending_dir/$filename"
    cp -- "$temp_dir/input" "$pending_file"
    if ln "$pending_file" "$inputs_dir/$year/" 2>/dev/null; then
        echo "$filename  Downloaded"
        downloaded=$((downloaded + 1))
    elif [ -e "$destination" ] || [ -L "$destination" ]; then
        echo "$filename  Skipped (already exists)"
        skipped=$((skipped + 1))
    else
        echo "$filename  Failed to save" >&2
        failed=$((failed + 1))
        break
    fi
    rm -rf -- "$pending_dir"
    pending_dir=
done
printf 'Downloaded: %s\nSkipped: %s\nFailed: %s\n' "$downloaded" "$skipped" "$failed"
[ "$failed" -eq 0 ]
