# Build guide

## Experimental runtime (Windows)

Review applicable upstream terms before acquiring source. From the repository root:

```powershell
python tools/prepare_engine.py --accept-upstream-terms
python tools/compare_engine.py
python tools/audit_alife.py
python -m unittest discover -s tests -p "test_*.py"
powershell -File tools/build_platform.ps1 -Runtime -Bootstrap
```

Preparation fetches three locked sources into ignored .upstream-work/ and recursively initializes the Android baseline submodules. Comparison produces a local JSON report. The optional explicit build applies the local runtime overlay, bootstraps the upstream SDK and applies its compatibility patches before Gradle. Upstream contract: JDK 17, Gradle 8.13, SDK 36, NDK r29, CMake 4.1.2. Expected runtime output: build/DeadAir-Android-0.6.2-runtime-debug.apk. It is not a validated Dead Air game build. Use a clean checkout for baseline-only builds without -Runtime. For migration from earlier overlays preserve local changes separately and prepare a fresh pinned checkout; the patcher rejects conflicting files.

## Reproduce the successful CI build

From a fresh Windows checkout with Git, Python and JDK 17 installed, after reviewing the upstream terms:

```powershell
git config --local core.longpaths true
python tools/prepare_engine.py --platform-only --accept-upstream-terms
python -m unittest discover -s tests -p "test_*.py" -v
powershell -File tools/build_platform.ps1 -Runtime -Bootstrap
```

The build script verifies dependency patches and the runtime APK. See [the recorded CI result](VALIDATION.md#first-successful-ci-build-060). The workflow uploads diagnostics by default, not APKs. Only after clearance, an authorized user may manually run Experimental Android ARM64 with `upload_apk` enabled.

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

See docs/VALIDATION.md for native library packaging checks and device diagnostics. The experimental CI workflow is intended for build validation; subsequent ordinary pushes do not trigger it.
