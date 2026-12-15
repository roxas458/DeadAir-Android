# Dead Air Android

Unofficial native Android adaptation of S.T.A.L.K.E.R. Dead Air 0.98b.

**Development milestone: 0.2.0 — Native X-Ray Source Integration & Android Portability (in progress).**

## Goals

- Native ARM64 C++ runtime, without Windows emulation.
- Compatibility with original Dead Air 0.98b data.
- Vulkan rendering, Android storage integration, touch controls and offline gameplay.

## Current status

Pinned Android X-Ray platform and Dead Air reference revisions are recorded in [upstreams.lock.json](upstreams.lock.json). Local preparation, source comparison and a manual upstream platform build entry point are available. The project includes independent data-layout diagnostics and an Android JNI probe. The Dead Air-specific engine merge has not happened; no playable APK or successful Android build is claimed.

## Development

See [build guide](docs/BUILD.md), [upstream audit](docs/UPSTREAM.md), [portability plan](docs/PORTABILITY.md) and [third-party notices](THIRD_PARTY_NOTICES.md).

## Attribution

This independent fan project is not affiliated with GSC Game World or the Dead Air team. Original engine, mod, and third-party authors retain their respective rights. Game assets are not distributed. Use legally obtained game data. Each upstream component's license and copyright notices must be retained; see the linked notices.
