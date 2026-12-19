# Testing the input downloaders

The [integration test suite](../bin/tests/test_download_inputs.py) exercises both downloaders from their
command-line entry points. It uses Python's standard library to run a mock Advent of Code HTTP server,
launch the scripts and inspect their output and downloaded files.

The suite covers six scenarios for both the shell and PowerShell implementations.

- Download only missing released days, preserve the exact file contents, and skip existing files on reruns.
- Select a year interactively and download a specific day from a 25-day event.
- Authenticate using either a raw cookie value or the `session=value` format.
- Reject an invalid session without creating files.
- Reject requests for unreleased days.
- Stop on rate limiting, unexpected HTML, or an empty response without saving invalid files.

The mock server listens on the local loopback interface and returns fake inputs. Each test uses a
temporary input directory through `AOC_INPUTS_DIR`. The real Advent of Code site, personal credentials,
and repository input files are unnecessary.

## Running the tests

On Linux, install Python 3.10 or later, `curl`, and PowerShell 7 (`pwsh`), then run from the repository root:

```sh
python3 bin/tests/test_download_inputs.py
```

The tests require no third-party Python packages. Python is used solely to run the integration test suite.

Windows PowerShell 5.1 is a supported target for the downloader. Its compatibility requires verification
on a Windows machine in addition to the Linux test suite.
