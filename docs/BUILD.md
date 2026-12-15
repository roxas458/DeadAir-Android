# Build guide

## Real upstream Android engine baseline (Windows)

Review applicable upstream terms before acquiring source. From the repository root:

```powershell
python tools/prepare_engine.py --accept-upstream-terms
python tools/compare_engine.py
powershell -File tools/build_platform.ps1 -Bootstrap
```

Preparation fetches three locked sources into ignored .upstream-work/ and recursively initializes the Android baseline submodules. Comparison produces a local JSON report. The optional explicit build bootstraps the upstream SDK and applies its own compatibility patches before Gradle. Upstream contract: JDK 17, Gradle 8.13, SDK 36, NDK r29, CMake 4.1.2. Output is the upstream platform validation APK, not Dead Air; no game-specific patches have been applied.

## Independent diagnostic app

JDK 17, Gradle 8.9, Android Gradle Plugin 8.7.3, SDK 35, NDK 27.0.12077973, CMake 3.22.1. Install through Android Studio, configure ANDROID_HOME or local.properties and use installed Gradle.

```sh
gradle -p android :app:assembleDebug
```

Expected output: android/app/build/outputs/apk/debug/app-debug.apk. This is a separate JNI diagnostic application.

## Host regression test

```sh
cmake -S . -B build/host
cmake --build build/host
ctest --test-dir build/host -C Debug --output-on-failure
```

Use a new fixture path or remove the previous generated test-data directory before repeating the test.

No automatic build workflow is enabled.
