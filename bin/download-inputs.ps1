#Requires -Version 5.1
[CmdletBinding()]
param(
    [ValidatePattern('^[0-9]{4}$')]
    [string]$Year,
    [ValidateRange(1, 25)]
    [int]$Day
)

$ErrorActionPreference = 'Stop'

function Get-Year {
    $currentYear = (Get-Date).Year
    if (-not $Year) {
        Write-Host 'Select an Advent of Code year:'
        foreach ($menuYear in $currentYear..2015) {
            Write-Host "  $menuYear"
        }
        $selectedYear = Read-Host 'Year'
    } else {
        $selectedYear = $Year
    }
    if ($selectedYear -notmatch '^[0-9]{4}$' -or
        [int]$selectedYear -lt 2015 -or [int]$selectedYear -gt $currentYear) {
        throw "Invalid year: $selectedYear"
    }
    return $selectedYear
}

function Get-SessionCookie {
    $session = $env:AOC_SESSION
    if (-not $session) {
        $secureSession = Read-Host 'Advent of Code session cookie' -AsSecureString
        $sessionPointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secureSession)
        try {
            $session = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($sessionPointer)
        } finally {
            [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($sessionPointer)
            $secureSession.Dispose()
        }
    }
    $session = $session -creplace '^session=', ''
    if ($session -cnotmatch '\A[a-zA-Z0-9._~%+=/-]+\z') {
        throw 'Invalid session cookie. Paste the value or session=value.'
    }
    return $session
}

function Get-AocResponse {
    param([string]$Url)
    $response = $client.GetAsync($Url).GetAwaiter().GetResult()
    if ([int]$response.StatusCode -ne 200) {
        $status = [int]$response.StatusCode
        try {
            if ($status -in 401, 403 -or
                ($status -eq 400 -and $response.Content.ReadAsStringAsync().GetAwaiter().GetResult() -match 'please log in')) {
                throw "Authentication failed (HTTP $status). Check your session cookie."
            }
            throw "HTTP $status requesting $Url"
        } finally {
            $response.Dispose()
        }
    }
    return $response
}

function Get-ReleasedDays {
    $response = Get-AocResponse "$baseUrl/$selectedYear"
    try {
        $calendar = $response.Content.ReadAsStringAsync().GetAwaiter().GetResult()
    } finally {
        $response.Dispose()
    }
    $dayLinks = [regex]::Matches($calendar, "href=""/$selectedYear/day/([0-9]+)""")
    $releasedDays = @($dayLinks | ForEach-Object { [int]$_.Groups[1].Value } | Sort-Object -Unique)
    if ($releasedDays.Count -eq 0) {
        throw "No released puzzles found for $selectedYear."
    }
    if ($Day) {
        if ($Day -notin $releasedDays) {
            throw "Day $Day is not available."
        }
        return $Day
    }
    return $releasedDays
}

function Save-PuzzleInput {
    param([int]$PuzzleDay, [string]$Destination)
    $response = Get-AocResponse "$baseUrl/$selectedYear/day/$PuzzleDay/input"
    try {
        if ($response.Content.Headers.ContentType.MediaType -ne 'text/plain') {
            throw 'Unexpected input content type.'
        }
        $content = $response.Content.ReadAsByteArrayAsync().GetAwaiter().GetResult()
        if ($content.Length -eq 0) {
            throw 'Empty puzzle input.'
        }
    } finally {
        $response.Dispose()
    }
    [void][IO.Directory]::CreateDirectory($yearDirectory)
    $temporaryFile = Join-Path $yearDirectory ([IO.Path]::GetRandomFileName())
    $stream = [IO.File]::Open($temporaryFile, [IO.FileMode]::CreateNew)
    try {
        try {
            $stream.Write($content, 0, $content.Length)
        } finally {
            $stream.Dispose()
        }
        try {
            [IO.File]::Move($temporaryFile, $Destination)
        } catch [IO.IOException] {
            if (Test-Path -LiteralPath $Destination) {
                return $false
            }
            throw
        }
        return $true
    } finally {
        [IO.File]::Delete($temporaryFile)
    }
}

$selectedYear = Get-Year
$baseUrl = 'https://adventofcode.com'
if ($env:AOC_TEST_BASE_URL) {
    if ($env:AOC_TEST_BASE_URL -notmatch '^http://127\.0\.0\.1:[0-9]+$') {
        throw 'Invalid test server.'
    }
    $baseUrl = $env:AOC_TEST_BASE_URL
}
$inputsDirectory = $env:AOC_INPUTS_DIR
if (-not $inputsDirectory) {
    $inputsDirectory = Join-Path (Split-Path -Parent $PSScriptRoot) 'inputs'
}
$yearDirectory = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath(
    (Join-Path $inputsDirectory $selectedYear)
)
$session = Get-SessionCookie

Add-Type -AssemblyName System.Net.Http
$handler = New-Object System.Net.Http.HttpClientHandler
$handler.AllowAutoRedirect = $false
$handler.UseCookies = $false
$client = New-Object System.Net.Http.HttpClient($handler)
$client.Timeout = [TimeSpan]::FromSeconds(30)
$client.DefaultRequestHeaders.Add('Cookie', "session=$session")
$client.DefaultRequestHeaders.Add('User-Agent', 'advent-of-code-input-downloader/1.0 (+https://github.com/thomastickle/advent-of-code)')

$downloaded = 0
$skipped = 0
$failed = 0
try {
    $days = Get-ReleasedDays
    foreach ($puzzleDay in $days) {
        $filename = 'day{0:00}.txt' -f $puzzleDay
        $destination = Join-Path $yearDirectory $filename
        if (Test-Path -LiteralPath $destination) {
            Write-Host "$filename  Skipped (already exists)"
            $skipped++
            continue
        }
        Start-Sleep -Seconds 2
        try {
            if (Save-PuzzleInput $puzzleDay $destination) {
                Write-Host "$filename  Downloaded"
                $downloaded++
            } else {
                Write-Host "$filename  Skipped (already exists)"
                $skipped++
            }
        } catch {
            Write-Host "$filename  Failed: $_"
            $failed++
            break
        }
    }
} finally {
    $client.Dispose()
}
Write-Host "Downloaded: $downloaded"
Write-Host "Skipped: $skipped"
Write-Host "Failed: $failed"
if ($failed -gt 0) {
    exit 1
}
