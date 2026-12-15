# Upstream integration audit

The platform baseline is OpenXRdroid16, with its native SDL2/ARM64/SAF/Vulkan host. Dead Air x64 and Refined are mod-specific references. Exact revisions are recorded in upstreams.lock.json; no source snapshots are redistributed. See tools/prepare_engine.py and tools/compare_engine.py.

## Windows porting checklist

| Area | Inspect | Android direction |
| --- | --- | --- |
| Entry point | WinMain, window messages | SDL / Android lifecycle |
| File access | Win32 paths, case assumptions | POSIX paths and app-private storage |
| Rendering | Direct3D, DXGI, HLSL | Vulkan, SPIR-V, mobile limits |
| Libraries | LoadLibrary, GetProcAddress | dlopen/dlsym or static linking |
| Threads | Windows synchronization, COM | portable C++/POSIX |
| Architecture | x86 intrinsics, assembly, pointer sizes | ARM64/NEON or portable fallback |
| Audio | Windows backends | Android-compatible audio |
| Scripting | Lua ABI, DLL loading | Android ARM64 build |
| Data | archives, fs configuration | original local data, no asset redistribution |

Initial review of actual CMake files confirms the Android baseline already has native engine and external library targets; Dead Air x64 also has Windows-specific MinGW image-base flags that must not be inherited on Android. Full file-level review, redistribution clearance, patch integration and runtime validation remain pending.
