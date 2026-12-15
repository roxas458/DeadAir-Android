# Dead Air Android

Unofficial native Android adaptation of S.T.A.L.K.E.R. Dead Air 0.98b.

**Development milestone: 0.6.2 — Native Game Boot & Dead Air Compatibility (build and device validation pending).**

## Goals

- Native ARM64 C++ runtime, without Windows emulation.
- Compatibility with original Dead Air 0.98b data.
- Vulkan rendering, Android storage integration, touch controls and offline gameplay.

## Current status

A reproducible local overlay targets the pinned OpenXRdroid16 Android engine, including its xrCore, xrEngine, xrGame, SDL2, LuaJIT, OpenAL Soft and Vulkan build graph. The overlay adds CoP-mode selection and loose gamedata staging through the upstream SAF bridge. A separate runtime launcher, loose-data space checks, Vulkan normalization safeguards and A-Life registration/data audit tools are included. An initial A-Life invalid-spawn compatibility patch, data layout validation, touch normalization and ARM64/Vulkan launcher checks are included. Version 0.6.2 adds archive completeness checks, a non-executing Lua bootstrap parser diagnostic, a parented-item A-Life null guard, finite detail-weight handling and touch release normalization. Version 0.6.1 compiled successfully in [run 49624782232](https://github.com/roxas458/DeadAir-Android/actions/runs/49624782232) with all 18 tests passing; it rejects the diagnostic fallback when retail resources are unavailable, corrects the fallback filesystem flavor, records the engine exit code, and expands device crash diagnostics. The first 0.6.0 native ARM64 build succeeded in [GitHub Actions run 49618302433](https://github.com/roxas458/DeadAir-Android/actions/runs/49618302433). All 16 overlay regression tests passed, and the 121,051,693-byte runtime APK passed its AArch64 library packaging checks. The binary was not uploaded because redistribution clearance has not been recorded. Device startup and gameplay still require independent validation. Full Dead Air-specific xrGame integration and original shader conversion are still pending. No playable APK is claimed.

## Development

See [validation checklist](docs/VALIDATION.md), [compatibility notes](docs/COMPATIBILITY.md), [runtime overlay](docs/RUNTIME.md), [build guide](docs/BUILD.md), [upstream audit](docs/UPSTREAM.md), [portability plan](docs/PORTABILITY.md) and [third-party notices](THIRD_PARTY_NOTICES.md).

## Attribution

This independent fan project is not affiliated with GSC Game World or the Dead Air team. Original engine, mod, and third-party authors retain their respective rights. Game assets are not distributed. Use legally obtained game data. Each upstream component's license and copyright notices must be retained; see the linked notices.
