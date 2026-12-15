# Dead Air 0.6.2 compatibility and renderer status

The runtime is an overlay of the pinned Android X-Ray tree, not a fully merged Dead Air engine. CoP mode alone does not establish script ABI or A-Life compatibility.

## Game compatibility gates

- Validate original fsgame aliases, the system/game LTX include graph and loose gamedata mounting; never rewrite original game files.
- Inventory local assets with python tools/audit_data.py PATH. Packed contents are not inspected.
- Compare Dead Air x64 and Android xrGame/xrScriptEngine APIs before importing specific gameplay changes. Validate original scripts and A-Life save/load against the actual game. A preliminary comparison of the pinned alife_simulator_script.cpp files found matching .def registration-name multisets; the source files differ in length and implementation. Reproduce the comparison with python tools/audit_alife.py. The 0.5.0 patcher adapts one xrGame A-Life function, CALifeSimulator__create: invalid vertex or object type now yields nullptr instead of throwing, based on the behavior in the pinned Dead Air x64 reference. This patch was included in the successful 0.6.0 native compilation, but its behavior has not been tested in Lua. Full gameplay merge and runtime validation remain pending.
- Archive checks remain delegated to upstream xrCore; loose files are staged separately.

## 0.6.2 integration

The new archive completeness check rejects partial mounts, and the Lua bootstrap parser reports syntax/load status without running retail scripts. The A-Life parented-item guard prevents a null dereference if object creation fails; this is a targeted adaptation, not a full gameplay merge. The shader detail-weight guard and touch-release changes require actual device validation.

## Rendering

The upstream world shader handles base textures, lightmaps, hemisphere lighting, detail textures and alpha testing. This milestone adds defensive normalization in the same shader, without changing its descriptor or push-constant ABI. It is not a conversion of original Dead Air HLSL. Terrain, environment shaders, memory residency and material fidelity still require actual level loading and GPU profiling.

## Launcher

An independent launcher uses the existing SDL activity and SAF interface, with persisted read permission and graphics scale/view distance. Upstream launcher sources and notices are retained; credits are also available in the About dialog. Runtime package ID remains org.deadair.android.runtime. The 0.5.0 launcher checks ARM64 and Vulkan availability; touch input is clamped to normalized coordinates and pressure. The engine rejects an empty resource layout.

## Validation

The local patcher checks exact upstream anchors and rejects unexpected local changes. Existing earlier overlays may conflict; use a fresh pinned checkout or preserve your local edits separately before reapplying. The 0.6.0 native ARM64 compilation and APK packaging succeeded in CI; see [VALIDATION.md](VALIDATION.md). Device execution and gameplay remain unverified.
