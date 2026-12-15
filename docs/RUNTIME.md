# Runtime overlay

This milestone adds an original integration overlay applied to a local, pinned OpenXRdroid16 checkout. It does not redistribute the upstream tree. The upstream CMake graph already links xrCore, xrEngine, xrGame, SDL2, LuaJIT, OpenAL Soft and Vulkan; this project uses that graph rather than the separate JNI probe.

The overlay targets the CoP engine flavor, corrects root detection when fsgame.ltx is at the selected root, stages loose gamedata from the existing read-only SAF bridge into app-private storage, and allows real engine preflight when loose files exist. The copy is streamed and checks file sizes when known; path traversal and case collisions are rejected. The staged data directory is replaced rather than mixing stale overlays. The upstream archive descriptor mirror remains intact.

The package ID is separate from the upstream app and the standalone diagnostics. Starting in 0.4.0 a separate Dead Air launcher is registered; upstream launcher sources remain intact, and credits are included in About and source notices. Source notices remain intact. This is a local integration experiment, not an official Dead Air runtime.

Limitations: requires the standard gamedata layout and compatible fsgame.ltx; large loose trees consume private storage and require additional free space during replacement. Case folding is ASCII-oriented; non-ASCII and custom aliases need testing. Android device lifecycle, original Dead Air gameplay/script ABI, archive compression, shader mapping, and file-level upstream changes are not validated. No original Direct3D shaders are converted by this overlay. 0.5.0 adds a limited A-Life compatibility patch, empty-layout rejection and touch-coordinate normalization; these are not device-validated. The existing upstream Vulkan renderer and SPIR-V build are reused.

Manual workflow (from repo root, after reviewing upstream terms):
```powershell
python tools/prepare_engine.py --accept-upstream-terms
python tools/compare_engine.py
python tools/audit_alife.py
python -m unittest discover -s tests -p "test_*.py"
powershell -File tools/build_platform.ps1 -Runtime -Bootstrap
```

The resulting APK, if compilation succeeds, is an experimental patched upstream runtime. The experimental GitHub Actions workflow runs manually or on changes to its workflow file on main. The first 0.6.0 native build passed; see [VALIDATION.md](VALIDATION.md). No public APK release is configured. Do not distribute until licenses, including dependency obligations, are reviewed.
