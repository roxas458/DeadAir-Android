# 0.2.0 integration contract

The selected platform baseline is OpenXRdroid16 at the pinned revision in upstreams.lock.json. Its real Android CMake graph includes SDL2, xrCore, xrGame, LuaJIT, OpenAL Soft, Vulkan, and the SAF bridge. The Android baseline is built in its own local checkout; it has not been merged with Dead Air yet. It remains experimental and its package ID is unchanged.

Dead Air x64 and Refined are comparison sources, not interchangeable runtime modules. Windows PE image-base settings and other Windows-only flags in Dead Air x64 are not part of Android ELF builds. Do not copy entire directories over the platform baseline. Review source comparison results by subsystem and port only necessary changes.

Known archive limitation: the upstream SAF bridge currently mirrors archives but not loose gamedata overlays. Dead Air needs validation of both packed and loose resources. The independent filesystem inventory in native/platform.cpp recognizes candidate archive filenames and fsgame.ltx in local filesystem trees, but does not parse/mount X-Ray archives and is not an Android SAF reader.

Dependency review: SDL2 and LuaJIT come from pinned upstream submodules, while OpenAL Soft and codecs use the Android baseline's pinned CMake downloads. Review respective license notices and source distribution obligations (including OpenAL Soft LGPL) before distributing an APK. Do not publish game assets.

Remaining: actual local source acquisition, source comparison report, Dead Air patch integration, JNI/SAF wiring, Android compile and gameplay tests.
