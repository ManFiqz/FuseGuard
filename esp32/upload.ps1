# FuseGuard ESP32 Upload & Monitor Helper
# Usage: .\upload.ps1           → auto-detect port, upload, open serial monitor
#        .\upload.ps1 -port COM3 → use specific port
#        .\upload.ps1 -monitor   → skip upload, just open serial monitor

param(
    [string]$port = "",
    [switch]$monitor
)

$env:PATH = "$env:PATH;C:\arduino-cli"
$FQBN     = "esp32:esp32:esp32"
$SKETCH   = "$PSScriptRoot\fuseguard_room_node"
$BAUD     = 115200

function Find-ESP32Port {
    # Prefer USB serial ports (CP210x, CH340) over Bluetooth virtual COM ports
    $usbPort = Get-PnpDevice -Class Ports -ErrorAction SilentlyContinue |
        Where-Object { $_.Status -eq "OK" -and $_.InstanceId -like "USB\*" } |
        ForEach-Object {
            if ($_.FriendlyName -match "\(COM(\d+)\)") { "COM$($Matches[1])" }
        } | Select-Object -First 1

    if ($usbPort) { return $usbPort }

    # Fall back to arduino-cli board list, skip Bluetooth entries
    $boards = arduino-cli board list 2>$null | Select-String "USB"
    if ($boards) {
        return ($boards[0] -split "\s+")[0].Trim()
    }
    return $null
}

# ── Detect port ──────────────────────────────────────────────────────────────
if (-not $port) {
    Write-Host "Scanning for connected boards..." -ForegroundColor Cyan
    $port = Find-ESP32Port
    if (-not $port) {
        Write-Host ""
        Write-Host "No ESP32 detected. Make sure:" -ForegroundColor Yellow
        Write-Host "  1. USB cable is plugged in"
        Write-Host "  2. Cable supports data (not charge-only)"
        Write-Host "  3. Driver is installed (CP2102 or CH340)"
        Write-Host ""
        Write-Host "Run 'arduino-cli board list' to see all detected boards."
        exit 1
    }
    Write-Host "Found board on: $port" -ForegroundColor Green
}

# ── Compile + Upload ─────────────────────────────────────────────────────────
if (-not $monitor) {
    Write-Host ""
    Write-Host "Compiling sketch..." -ForegroundColor Cyan
    arduino-cli compile --fqbn $FQBN $SKETCH
    if ($LASTEXITCODE -ne 0) {
        Write-Host ""
        Write-Host "Compile failed. Check the sketch for errors." -ForegroundColor Red
        exit 1
    }
    Write-Host "Compile successful." -ForegroundColor Green

    Write-Host ""
    Write-Host "Uploading to $port ..." -ForegroundColor Cyan
    arduino-cli upload --fqbn $FQBN --port $port $SKETCH
    if ($LASTEXITCODE -ne 0) {
        Write-Host ""
        Write-Host "Upload failed. Common fixes:" -ForegroundColor Red
        Write-Host "  - Hold the BOOT button on the ESP32 while upload starts, release when 'Connecting...' appears"
        Write-Host "  - Try a different USB cable"
        Write-Host "  - Check Device Manager to confirm the COM port is not in use"
        exit 1
    }
    Write-Host "Upload successful." -ForegroundColor Green
    Start-Sleep -Seconds 2
}

# ── Serial monitor ───────────────────────────────────────────────────────────
Write-Host ""
Write-Host "Opening serial monitor on $port at $BAUD baud..." -ForegroundColor Cyan
Write-Host "Press Ctrl+C to exit." -ForegroundColor DarkGray
Write-Host ""
arduino-cli monitor --port $port --config baudrate=$BAUD
