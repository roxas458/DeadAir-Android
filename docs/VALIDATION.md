# 0.6.1 experimental build validation

The target is the actual pinned X-Ray Android native graph, not the standalone diagnostic app. The local overlay is applied before compiling xrCore, xrEngine, xrGame, SDL2, LuaJIT, OpenAL Soft and Vulkan shaders.

## Build acceptance

- Python overlay regression tests pass.
- Android SDK/NDK bootstrap and native Gradle build finish successfully.
- APK exists and contains ARM64 libmain.so, SDL2 and OpenAL; no other ABI is expected.
- Record APK SHA-256 and native library inventory. APK packaging alone does not demonstrate gameplay.

## First successful CI build (0.6.0)

- [Run 49618302433](https://github.com/roxas458/DeadAir-Android/actions/runs/49618302433), source commit `836c61e36674248543639b7683d19d55bd555d34`.
- 16 overlay regression tests passed; native Gradle build succeeded in 21m 57s.
- APK: `DeadAir-Android-0.6.0-runtime-debug.apk` (121,051,693 bytes).
- SHA-256: `d605e6da792b792f5207c0a1460bf04f4f3324d3f87cea8162a1664448554527`.
- AArch64 ELF checks passed for libmain.so, libSDL2.so, libc++_shared.so and libopenal.so.
- Diagnostics were uploaded; APK upload was skipped by the redistribution gate. This digest identifies that build only, not subsequent rebuilds.

## 0.6.1 runtime changes

- Refuse diagnostic fallback when no usable retail archives or loose resources are present.
- Use CoP filesystem aliases for the fallback configuration.
- Record native engine return code and launcher startup exceptions.
- Capture device model, Android version and native/Java crash buffers without clearing logs.
- New build and device validation pending. The recorded 0.6.0 digest above does not apply to 0.6.1.

## Device acceptance (requires a physical Vulkan-capable ARM64 device and original game data)

1. Build locally using [BUILD.md](BUILD.md), or obtain an authorized experimental APK. Install with `adb install -r build/DeadAir-Android-0.6.1-runtime-debug.apk`.
2. Extract a legally obtained Dead Air 0.98b installation to a user-accessible folder. Select its root containing `fsgame.ltx` and original resource directories (not the bin folder or the gamedata folder alone). Keep the original data unchanged. Ensure enough free private storage for loose resource staging.
3. Launch Dead Air Android. Record the device model, Android version, Vulkan availability and whether folder permission survives reopening the launcher.
4. Launch the runtime and record whether it starts, whether the original main menu renders, and any error text. Only if the menu works, attempt a new game, movement, audio, pause/resume and clean exit.
5. Collect diagnostics with `powershell -File tools/device_log.ps1`. Record the APK SHA-256, game version, and first failing step. Review logs for personal information; never share game assets.

Device results: **not yet tested**.

The upstream renderer is incomplete; the Dead Air-specific xrGame merge remains partial. No main menu, device or gameplay result is assumed from CI. Redistribution of a binary requires review of all applicable upstream and dependency terms. The public CI workflow therefore retains diagnostics by default; APK upload is an explicitly opted-in manual run after license clearance.
