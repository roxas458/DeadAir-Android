# Explicit manual build of the upstream baseline or the local Dead Air overlay.
param([switch]$Bootstrap, [switch]$Runtime)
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
if ($Runtime) {
    & python (Join-Path $root 'tools/apply_runtime.py')
    if ($LASTEXITCODE -ne 0) { throw 'Runtime overlay failed.' }
} elseif (Test-Path (Join-Path $engine 'android/app/src/main/cpp/deadair_loose.hpp')) {
    throw 'Runtime overlay is present; specify -Runtime or use a clean platform checkout.'
}
& python (Join-Path $root 'tools/reconcile_gamespy.py')
if ($LASTEXITCODE -ne 0) { throw 'GameSpy compatibility reconciliation failed.' }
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
    if (Test-Path $sdk) {
        $env:ANDROID_SDK_ROOT = (Resolve-Path $sdk).Path
        $env:ANDROID_HOME = $env:ANDROID_SDK_ROOT
    }
    & './android/gradlew.bat' -p android :app:assembleDebug --stacktrace --no-daemon
    if ($LASTEXITCODE -ne 0) { throw 'Gradle build failed.' }
    $apk = Join-Path $engine 'android/app/build/outputs/apk/debug/app-debug.apk'
    if (!(Test-Path $apk)) { throw 'Expected APK missing.' }
    if ($Runtime) {
        $out = Join-Path $root 'build'
        New-Item -ItemType Directory -Force $out | Out-Null
        $version = (Get-Content (Join-Path $root 'VERSION') -Raw).Trim()
        $named = Join-Path $out "DeadAir-Android-$version-runtime-debug.apk"
        Copy-Item $apk $named -Force
        & python (Join-Path $root 'tools/verify_apk.py') $named --out (Join-Path $out 'apk-validation.json')
        if ($LASTEXITCODE -ne 0) { throw 'APK packaging verification failed.' }
        Write-Output "Experimental runtime APK (not gameplay-validated): $named"
    } else { Write-Output "Upstream platform validation APK only: $apk" }
} finally {
    Pop-Location
}
