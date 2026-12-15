# Explicit manual build of the upstream platform baseline, not Dead Air.
param([switch]$Bootstrap)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$engine = Join-Path $root '.upstream-work/android'
if (!(Test-Path (Join-Path $engine 'android/gradlew.bat'))) {
    throw 'Prepare the pinned upstream tree with tools/prepare_engine.py first.'
}
$lock = Get-Content (Join-Path $root 'upstreams.lock.json') -Raw | ConvertFrom-Json
$expected = ($lock.projects | Where-Object id -eq 'android').revision
$actual = git -C $engine rev-parse HEAD
if ($LASTEXITCODE -ne 0 -or $actual -ne $expected) { throw 'Platform revision mismatch.' }
Push-Location $engine
try {
    if ($Bootstrap) {
        & './misc/android/bootstrap-sdk.ps1' -AcceptLicenses
        if (!$?) { throw 'SDK bootstrap failed.' }
    } else {
        & './misc/android/apply-submodule-patches.ps1'
        if (!$?) { throw 'Submodule patches failed.' }
    }
    $sdk = Join-Path (Split-Path -Parent $engine) '.toolchains/android-sdk'
    if (Test-Path $sdk) { $env:ANDROID_SDK_ROOT = (Resolve-Path $sdk).Path }
    & './android/gradlew.bat' -p android :app:assembleDebug
    if ($LASTEXITCODE -ne 0) { throw 'Gradle build failed.' }
    $apk = Join-Path $engine 'android/app/build/outputs/apk/debug/app-debug.apk'
    if (!(Test-Path $apk)) { throw 'Expected APK missing.' }
    Write-Output "Upstream platform validation APK only: $apk"
} finally {
    Pop-Location
}
