# Dead Air Android

Unofficial native Android adaptation of S.T.A.L.K.E.R. Dead Air 0.98b.

**Development milestone: 0.4.0 — Advanced Dead Air Compatibility & Native Rendering (experimental, unbuilt).**

## Goals

- Native ARM64 C++ runtime, without Windows emulation.
- Compatibility with original Dead Air 0.98b data.
- Vulkan rendering, Android storage integration, touch controls and offline gameplay.

## Current status

A reproducible local overlay targets the pinned OpenXRdroid16 Android engine, including its xrCore, xrEngine, xrGame, SDL2, LuaJIT, OpenAL Soft and Vulkan build graph. The overlay adds CoP-mode selection and loose gamedata staging through the upstream SAF bridge. A separate runtime launcher, loose-data space checks, Vulkan normalization safeguards and A-Life registration/data audit tools are included. The integration scripts have been committed; the upstream source checkout, overlay application, Android compilation and gameplay verification have not been performed here. Dead Air-specific xrGame changes and original shader conversion are still pending. No playable APK is claimed.

## Development

See [compatibility notes](docs/COMPATIBILITY.md), [runtime overlay](docs/RUNTIME.md), [build guide](docs/BUILD.md), [upstream audit](docs/UPSTREAM.md), [portability plan](docs/PORTABILITY.md) and [third-party notices](THIRD_PARTY_NOTICES.md).

## Attribution

This independent fan project is not affiliated with GSC Game World or the Dead Air team. Original engine, mod, and third-party authors retain their respective rights. Game assets are not distributed. Use legally obtained game data. Each upstream component's license and copyright notices must be retained; see the linked notices.
