# Upstream integration audit

## Preliminary findings

OpenXRdroid16 already describes ARM64, SDL, Storage Access Framework, OpenAL Soft and an incremental Vulkan renderer. Its README explicitly states that campaign completion is not yet possible. Dead Air x64 and Refined are candidates for the mod-specific runtime. Refined has its own engine changes; do not combine entire divergent engines indiscriminately.

## Integration strategy

Select the Android-capable OpenXRay tree as a platform reference; evaluate Dead Air-specific changes as a separate patch series. Final engine baseline remains undecided pending source and ABI comparison.

Audit before copying code: exact upstream commit, license and provenance, submodules, build dependencies, platform assumptions, differences in game records and scripting, and whether redistribution is permitted. Preserve notices in imported files. Use the local audit script to fetch reference trees outside tracked source directories; this is not integration.

## Windows porting checklist (pending source scan)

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

Acceptance: actual source inventory, reviewed notices, pinned revisions, compilable Android targets, and runtime validation. None of those latter milestones is claimed by the initial scaffold.
