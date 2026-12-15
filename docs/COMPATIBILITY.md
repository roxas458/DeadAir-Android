# Dead Air 0.4.0 compatibility and renderer status

The runtime is an overlay of the pinned Android X-Ray tree, not a fully merged Dead Air engine. CoP mode alone does not establish script ABI or A-Life compatibility.

## Game compatibility gates

- Validate original fsgame aliases, the system/game LTX include graph and loose gamedata mounting; never rewrite original game files.
- Inventory local assets with python tools/audit_data.py PATH. Packed contents are not inspected.
- Compare Dead Air x64 and Android xrGame/xrScriptEngine APIs before importing specific gameplay changes. Validate original scripts and A-Life save/load against the actual game. A preliminary comparison of the pinned alife_simulator_script.cpp files found matching .def registration-name multisets; the source files differ in length and implementation. Reproduce the comparison with python tools/audit_alife.py. No gameplay merge or runtime validation is claimed yet.
- Archive checks remain delegated to upstream xrCore; loose files are staged separately.

## Rendering

The upstream world shader handles base textures, lightmaps, hemisphere lighting, detail textures and alpha testing. This milestone adds defensive normalization in the same shader, without changing its descriptor or push-constant ABI. It is not a conversion of original Dead Air HLSL. Terrain, environment shaders, memory residency and material fidelity still require actual level loading and GPU profiling.

## Launcher

An independent launcher uses the existing SDL activity and SAF interface, with persisted read permission and graphics scale/view distance. Upstream launcher sources and notices are retained; credits are also available in the About dialog. Runtime package ID remains org.deadair.android.runtime.

## Validation

The local patcher checks exact upstream anchors and rejects unexpected local changes. Existing 0.3.0 overlays may conflict; use a fresh pinned checkout or preserve your local edits separately before reapplying. No APK or successful Android compilation is claimed.
