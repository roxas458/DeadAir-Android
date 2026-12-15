# 0.6.0 experimental build validation

The target is the actual pinned X-Ray Android native graph, not the standalone diagnostic app. The local overlay is applied before compiling xrCore, xrEngine, xrGame, SDL2, LuaJIT, OpenAL Soft and Vulkan shaders.

## Build acceptance

- Python overlay regression tests pass.
- Android SDK/NDK bootstrap and native Gradle build finish successfully.
- APK exists and contains ARM64 libmain.so, SDL2 and OpenAL; no other ABI is expected.
- Record APK SHA-256 and native library inventory. APK packaging alone does not demonstrate gameplay.

## Device acceptance (requires a physical Vulkan-capable ARM64 device and original game data)

Install the experimental APK locally with adb install -r PATH_TO_APK, open Dead Air Android, select the original game directory, then launch. Check persisted SAF access, native startup and the original main menu. Test pause/resume and collect logs using tools/device_log.ps1. Do not include game assets in logs or artifacts. Review logs before sharing them.

The upstream renderer is incomplete; the Dead Air-specific xrGame merge remains partial. No main menu, device or gameplay result is assumed from CI. Redistribution of a binary requires review of all applicable upstream and dependency terms. The public CI workflow therefore retains diagnostics by default; APK upload is an explicitly opted-in manual run after license clearance.
