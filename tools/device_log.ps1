# Collect diagnostics from a connected Android device after manually testing the runtime.
param([string]$Output = "build/device-log.txt")
$ErrorActionPreference = 'Stop'
if (!(Get-Command adb -ErrorAction SilentlyContinue)) { throw 'adb not found. Install Android SDK Platform Tools.' }
$parent = Split-Path -Parent $Output
if ($parent) { New-Item -ItemType Directory -Force $parent | Out-Null }
& adb shell getprop ro.product.cpu.abilist
if ($LASTEXITCODE -ne 0) { throw 'No accessible Android device.' }
& adb logcat -d -v threadtime -s OpenXRay AndroidRuntime SDL Vulkan vulkan DEBUG | Set-Content -Encoding utf8 $Output
if ($LASTEXITCODE -ne 0) { throw 'adb logcat failed.' }
Write-Output "Saved $Output. Review for personal paths or other sensitive information before sharing."
