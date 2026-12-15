# Capture native and Java failures after a device test without clearing the logs.
param([string]$Output = "build/device-log.txt", [string]$Serial = "")
$ErrorActionPreference = 'Stop'
if (!(Get-Command adb -ErrorAction SilentlyContinue)) { throw 'adb not found. Install Android SDK Platform Tools.' }
$target = @()
if ($Serial) { $target = @('-s', $Serial) }
$state = & adb @target get-state
if ($LASTEXITCODE -ne 0 -or "$state".Trim() -ne 'device') { throw 'Select an authorized connected device with -Serial if needed.' }
$parent = Split-Path -Parent $Output
if ($parent) { New-Item -ItemType Directory -Force $parent | Out-Null }
@("Dead Air Android device diagnostics", "Collected UTC: $([DateTime]::UtcNow.ToString('o'))") | Set-Content -Encoding utf8 $Output
foreach ($prop in @('ro.product.model', 'ro.build.version.release', 'ro.product.cpu.abilist')) {
    $value = & adb @target shell getprop $prop
    if ($LASTEXITCODE -ne 0) { throw "Cannot read $prop" }
    "$prop = $value" | Add-Content -Encoding utf8 $Output
}
& adb @target logcat -b main -b system -b crash -d -v threadtime -s OpenXRay DeadAirLauncher AndroidRuntime SDL Vulkan vulkan DEBUG libc ActivityManager | Add-Content -Encoding utf8 $Output
if ($LASTEXITCODE -ne 0) { throw 'adb logcat failed.' }
Write-Output "Saved $Output. Review for personal paths and unrelated app information before sharing."
