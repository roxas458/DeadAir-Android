"""Apply a small, reviewable Dead Air overlay to the pinned local Android tree."""
from pathlib import Path
import json
import subprocess

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / ".upstream-work/android"
HOST = Path("android/app/src/main/cpp/android_main.cpp")
GRADLE = Path("android/app/build.gradle")
MANIFEST = Path("android/app/src/main/AndroidManifest.xml")
STRINGS = Path("android/app/src/main/res/values/strings.xml")
SHADER = HOST.parent / "shaders/world.frag"
LAUNCHER = Path("android/app/src/main/java/org/openxray/android/DeadAirLauncherActivity.java")
ALIFE = Path("src/xrGame/alife_simulator_script.cpp")
SDL_ACTIVITY = LAUNCHER.with_name("OpenXRayActivity.java")
LUAJIT_CMAKE = Path("Externals/LuaJIT-proj/CMakeLists.txt")
RENDER_DEVICE = HOST.with_name("AndroidVulkanRenderDevice.cpp")
GRADLE_PROPERTIES = Path("android/gradle.properties")
ANDROID_CMAKE = HOST.with_name("CMakeLists.txt")

def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Expected exactly one upstream anchor: {old[:100]!r}")
    return text.replace(old, new, 1)

def patch_host(text):
    text = replace_once(text, '#include <SDL.h>', '#include <SDL.h>\n#include <filesystem>\n#include <fstream>')
    text = replace_once(text, '    if (layout.gameRoot.empty())', '    if (bestFsgame.empty() && layout.gameRoot.empty())')
    # Do not silently use the fallback host when a real installation is missing.
    text = replace_once(text, '    const int coreTestResult = xrCoreAndroidSmokeTest();', '''    if (!gameDetected)
    {
        __android_log_write(ANDROID_LOG_ERROR, LogTag, "Select a Dead Air installation with fsgame.ltx or archives");
        return 22;
    }
    const int coreTestResult = xrCoreAndroidSmokeTest();''')
    text = replace_once(text, '    layout.flavor = flavor;', '    // CoP mode is a compatibility choice, not proof of data validity.\n    layout.flavor = GameFlavor::CallOfPripyat;')
    text = replace_once(text, 'bool VerifyOptionalArchiveFixture()', '#include "deadair_loose.hpp"\n\nbool VerifyOptionalArchiveFixture()')
    text = replace_once(text, '    archiveMirror.Initialize(fixtureRoot, layout);', '''    archiveMirror.Initialize(fixtureRoot, layout);
    size_t looseCount = 0;
    if (!da_loose::stage(fixtureRoot, layout, treeFiles, looseCount))
    {
        __android_log_write(ANDROID_LOG_ERROR, LogTag, "Dead Air loose gamedata staging failed");
        SDL_Quit();
        return 21;
    }
    __android_log_print(ANDROID_LOG_INFO, LogTag, "Dead Air loose files staged: %zu", looseCount);''')
    text = replace_once(text, 'const bool hasArchives = archiveMirror.size() > 1;', 'const bool hasArchives = archiveMirror.size() > 1 || looseCount > 0 ||\n        (archiveMirror.size() == 1 && !layout.fsgameRelativePath.empty());')
    text = replace_once(text, '    return !layout.archives.empty() || layout.flavor != GameFlavor::Unknown;', '''    return !layout.archives.empty() || !layout.fsgameRelativePath.empty() ||
        std::any_of(files.begin(), files.end(), [&](const SafDiscoveredFile& file) {
            const auto relative = LowerName(PathRelativeToRoot(file.path, layout.gameRoot));
            return relative.rfind("gamedata/", 0) == 0;
        });''')
    text = replace_once(text, '? SynthesizeFsgame(GameFlavor::ShadowOfChernobyl) : layout.fsgameContent;',
        '? SynthesizeFsgame(GameFlavor::CallOfPripyat) : layout.fsgameContent;')
    text = patch_retail_start(text)
    return patch_game_preflight(text)

def patch_game_preflight(text):
    text = replace_once(text,
        '    archiveMirror.Initialize(fixtureRoot, layout);',
        '''    archiveMirror.Initialize(fixtureRoot, layout);
    if (archiveMirror.size() != layout.archives.size())
    {
        __android_log_print(ANDROID_LOG_ERROR, LogTag,
            "Dead Air archive mounting incomplete: %zu of %zu; check storage permissions and archive integrity",
            archiveMirror.size(), layout.archives.size());
        SDL_Quit();
        return 24;
    }''')
    text = replace_once(text,
        '    if (!bestFsgame.empty() && ReadSafFileText(layout.fsgameRelativePath, layout.fsgameContent))',
        '''    if (!bestFsgame.empty() && !ReadSafFileText(layout.fsgameRelativePath, layout.fsgameContent))
    {
        __android_log_write(ANDROID_LOG_ERROR, LogTag, "Dead Air: selected fsgame.ltx is unreadable");
        return false;
    }
    if (!bestFsgame.empty())''')
    text = replace_once(text, '    const bool valueMatches = result == 0',
        '''    if (result != 0)
        __android_log_print(ANDROID_LOG_ERROR, LogTag, "LuaJIT smoke test error code: %d", result);
    const bool valueMatches = result == 0''')
    # Parse the retail bootstrap through LuaJIT, but never execute it outside
    # the real engine state. A parser mismatch is diagnostic, not a hard gate:
    # some installations depend on custom script loaders.
    text = replace_once(text, '        const size_t size = reader->length();\n        FS.r_close(reader);\n        if (size == 0 && resource.required)',
        '''        const size_t size = reader->length();
        if (size > 0 && std::strcmp(resource.purpose, "Lua bootstrap") == 0)
        {
            lua_State* state = luaL_newstate();
            if (state)
            {
                const int status = luaL_loadbuffer(state,
                    static_cast<const char*>(static_cast<const void*>(reader->pointer())),
                    size, "@_g.script");
                __android_log_print(status == 0 ? ANDROID_LOG_INFO : ANDROID_LOG_WARN,
                    LogTag, "Dead Air Lua bootstrap parse status: %d (not executed)", status);
                lua_close(state);
            }
            else
                __android_log_write(ANDROID_LOG_WARN, LogTag, "Lua bootstrap parser state allocation failed");
        }
        FS.r_close(reader);
        if (size == 0 && resource.required)''')
    return replace_once(text, 'Game execution resource preflight passed (%zu required files)',
        'Game execution resource preflight passed (%zu resource checks, including optional)')


def patch_retail_start(text):
    text = replace_once(text, '    if (archiveMirror.size() == 1)\n    {\n        __android_log_write(ANDROID_LOG_WARN, LogTag,\n            "Only one archive found; treating it as an incomplete installation");\n    }', '''    if (!hasArchives)
    {
        __android_log_write(ANDROID_LOG_ERROR, LogTag,
            "Dead Air: no usable retail resources; refusing diagnostic fallback");
        Core._destroy();
        SDL_Quit();
        return 23;
    }''')
    return replace_once(text, '        return application.Run();', '''        const int result = application.Run();
        __android_log_print(ANDROID_LOG_INFO, LogTag, "Dead Air engine exit code: %d", result);
        return result;''')

def patch_gradle(text):
    text = replace_once(text, "applicationId 'org.openxray.android'", "applicationId 'org.deadair.android.runtime'")
    text = replace_once(text, "versionCode 8", "versionCode 13")
    return replace_once(text, "versionName '0.8.0-alpha.1'", "versionName '0.6.2-dev'")

def patch_manifest(text):
    return replace_once(text, 'android:name=".LauncherActivity"', 'android:name=".DeadAirLauncherActivity"')

def patch_strings(text):
    return replace_once(text, '<string name="app_name">OpenXRdroid16</string>', '<string name="app_name">Dead Air Android</string>')

def patch_shader(text):
    text = replace_once(text, "void main()", """vec3 daSafeNormal(vec3 v, vec3 fallback)
{
    float lengthSquared = dot(v, v);
    return (lengthSquared > 1e-12 && lengthSquared < 1e20)
        ? v * inversesqrt(lengthSquared) : fallback;
}

void main()""")
    text = replace_once(text, "normalize(vertexNormal)", "daSafeNormal(vertexNormal, vec3(0.0, 1.0, 0.0))")
    old = """normalize(vec3(constants.ambientAndSunDirectionX.a,
            constants.hemiAndSunDirectionY.a, constants.sunColorAndDirectionZ.a))"""
    if text.count(old) != 2:
        raise ValueError("Unexpected upstream sun-direction shader")
    return patch_shader_detail(text.replace(old, """daSafeNormal(vec3(constants.ambientAndSunDirectionX.a,
            constants.hemiAndSunDirectionY.a, constants.sunColorAndDirectionZ.a), vec3(0.0, -1.0, 0.0))"""))

 
def patch_shader_detail(text):
    return replace_once(text,
        "float detailWeight = 1.0 - smoothstep(0.08, 0.35, footprint);",
        """// Suppress detail contribution on non-finite UV derivatives.
        float detailWeight = (footprint >= 0.0 && footprint < 1e6)
            ? 1.0 - smoothstep(0.08, 0.35, footprint) : 0.0;""")


def patch_alife(text):
    # Compatibility behavior observed in DeadAir Engine x64, pinned in
    # upstreams.lock.json: invalid spawn requests return Lua nil rather than
    # throwing. This small adaptation retains the upstream file and notices.
    old = """    THROW2(vertex, "Invalid spawn id!");

    CSE_ALifeDynamicObject* spawn = smart_cast<CSE_ALifeDynamicObject*>(&vertex->data()->object());
    THROW(spawn);

    CSE_ALifeDynamicObject* object;"""
    new = """    if (vertex == nullptr)
    {
        Msg("! Dead Air compatibility: unknown A-Life spawn identifier");
        return nullptr;
    }
    CSE_ALifeDynamicObject* spawn = smart_cast<CSE_ALifeDynamicObject*>(&vertex->data()->object());
    if (spawn == nullptr)
    {
        Msg("! Dead Air compatibility: invalid A-Life object type");
        return nullptr;
    }
    CSE_ALifeDynamicObject* object = nullptr;"""
    text = replace_once(text, old, new)
    return patch_alife_parent_item(text)


def patch_alife_parent_item(text):
    # Match the null guard in the pinned Dead Air x64 compatibility reference.
    return replace_once(text,
        '    CSE_Abstract* item = self->spawn_item(section, position, level_vertex_id, game_vertex_id, id_parent, false);\n    item->Spawn_Write(packet, FALSE);',
        '''    CSE_Abstract* item = self->spawn_item(section, position, level_vertex_id, game_vertex_id, id_parent, false);
    if (!item)
    {
        Msg("! Dead Air compatibility: unable to create parented item");
        return nullptr;
    }
    item->Spawn_Write(packet, FALSE);''')


def patch_touch(text):
    old = """            float pressure = Math.min(1.0f, event.getPressure(index));
            SDLActivity.onNativeTouch(deviceId, event.getPointerId(index), action,
                event.getX(index) / width, event.getY(index) / height, pressure);"""
    new = """            if (index < 0 || index >= event.getPointerCount()) return;
            boolean released = action == MotionEvent.ACTION_UP || action == MotionEvent.ACTION_POINTER_UP;
            float pressure = released ? 0.0f : unit(event.getPressure(index));
            SDLActivity.onNativeTouch(deviceId, event.getPointerId(index), action,
                unit(event.getX(index) / width), unit(event.getY(index) / height), pressure);"""
    text = replace_once(text, old, new)
    return replace_once(text, "        private static void forwardTouch(", """        private static float unit(float value) {
            if (Float.isNaN(value)) return 0.0f;
            return Math.max(0.0f, Math.min(1.0f, value));
        }

        private static void forwardTouch(""")


def patch_luajit_cmake(text):
    # Pass semicolon-separated host flags as single CMake cache arguments.
    for flag in ("HOST_ACFLAGS", "HOST_ALDFLAGS"):
        old = '-D' + flag + '="${' + flag + '}"'
        new = '"-D' + flag + '=${' + flag + '}"'
        if text.count(old) != 2:
            raise ValueError("Unexpected LuaJIT host flags: " + flag)
        text = text.replace(old, new)
    for tool in ("MINILUA", "BUILDVM"):
        old = 'COMMAND "${OPENXRAY_HOST_CMAKE_COMMAND}" --build ${' + tool + '_BINARY_DIR} --config Release --verbose'
        if text.count(old) != 1:
            raise ValueError("Unexpected LuaJIT host build command")
        if tool == "MINILUA":
            text = text.replace(old, old + '\n        DEPENDS "${LUAJIT_DIR}/host/minilua.c" "${CMAKE_CURRENT_SOURCE_DIR}/HostBuildTools/minilua/CMakeLists.txt"\n        VERBATIM', 1)
    return replace_once(text,
        '            "${CMAKE_CURRENT_SOURCE_DIR}/HostBuildTools/buildvm/CMakeLists.txt"\n    )',
        '            "${CMAKE_CURRENT_SOURCE_DIR}/HostBuildTools/buildvm/CMakeLists.txt"\n        VERBATIM\n    )')


def patch_render_device(text):
    # The pinned renderer API requires a model-to-world 3x3 rotation.
    # Level and dynamic draws use their own transforms; vegetation uses
    # already world-space vertices and the renderer's identity fallback.
    text = replace_once(text,
        "            renderer.SubmitWorldMesh(levelMesh, draw.firstIndex, draw.indexCount,\n                draw.vertexOffset, &worldViewProjection._11, draw.texture,",
        """            const float rotation[9] = {
                draw.transform._11, draw.transform._12, draw.transform._13,
                draw.transform._21, draw.transform._22, draw.transform._23,
                draw.transform._31, draw.transform._32, draw.transform._33};
            renderer.SubmitWorldMesh(levelMesh, draw.firstIndex, draw.indexCount,
                draw.vertexOffset, &worldViewProjection._11, rotation, draw.texture,""")
    text = replace_once(text,
        "                &Device.mFullTransform._11, model.texture, 0, 0, 0, 1.f, 8u | 16u);",
        "                &Device.mFullTransform._11, nullptr, model.texture, 0, 0, 0, 1.f, 8u | 16u);")
    text = replace_once(text,
        "        dynamicDraws.push_back(draw);",
        """        const float rotation[9] = {
            transform._11, transform._12, transform._13,
            transform._21, transform._22, transform._23,
            transform._31, transform._32, transform._33};
        std::memcpy(draw.worldRotation, rotation, sizeof(draw.worldRotation));
        dynamicDraws.push_back(draw);""")
    return replace_once(text,
        "            draw.worldViewProjection, draw.texture, 0, 0, 0, 1.f,",
        "            draw.worldViewProjection, draw.worldRotation, draw.texture, 0, 0, 0, 1.f,")

def patch_gradle_properties(text):
    text = replace_once(text, "org.gradle.jvmargs=-Xmx4g", "org.gradle.jvmargs=-Xmx6g")
    return replace_once(text, "org.gradle.parallel=true", "org.gradle.parallel=false")

def patch_android_cmake(text):
    # The failed build emitted >84k copies of the legacy override warning.
    # Keep every compiler error and other warning category enabled.
    anchor = "set(XRAY_USE_LUAJIT ON CACHE BOOL \"\" FORCE)"
    return replace_once(text, anchor,
        """if(CMAKE_CXX_COMPILER_ID MATCHES "Clang")
    add_compile_options($<$<COMPILE_LANGUAGE:CXX>:-Wno-inconsistent-missing-override>)
endif()

""" + anchor)


def original(path, revision):
    return subprocess.check_output(["git", "-C", str(ENGINE), "show", f"{revision}:{path.as_posix()}"]).decode("utf-8").replace("\r\n", "\n")

def main():
    lock = json.loads((ROOT / "upstreams.lock.json").read_text())
    rev = next(p["revision"] for p in lock["projects"] if p["id"] == "android")
    head = subprocess.check_output(["git", "-C", str(ENGINE), "rev-parse", "HEAD"], text=True).strip()
    if head != rev:
        raise RuntimeError("Unexpected upstream HEAD")
    modifications = [(HOST, patch_host), (GRADLE, patch_gradle), (MANIFEST, patch_manifest),
                     (STRINGS, patch_strings), (SHADER, patch_shader), (ALIFE, patch_alife), (SDL_ACTIVITY, patch_touch), (LUAJIT_CMAKE, patch_luajit_cmake),
                     (RENDER_DEVICE, patch_render_device), (GRADLE_PROPERTIES, patch_gradle_properties),
                     (ANDROID_CMAKE, patch_android_cmake)]
    writes = []
    for path, patch in modifications:
        base = original(path, rev)
        desired = patch(base)
        dest = ENGINE / path
        if dest.read_text(encoding="utf-8") not in (base, desired):
            raise RuntimeError(f"Local modifications conflict: {path}")
        writes.append((dest, desired))
    header = ENGINE / HOST.parent / "deadair_loose.hpp"
    desired = (ROOT / "overlays/deadair_loose.hpp").read_text(encoding="utf-8")
    if header.exists() and header.read_text(encoding="utf-8") != desired:
        raise RuntimeError(f"Local modifications conflict: {header}")
    writes.append((header, desired))
    launcher = ENGINE / LAUNCHER
    desired = (ROOT / "overlays/DeadAirLauncherActivity.java").read_text(encoding="utf-8")
    if launcher.exists() and launcher.read_text(encoding="utf-8") != desired:
        raise RuntimeError(f"Local modifications conflict: {launcher}")
    writes.append((launcher, desired))
    # The pinned platform has minilua but omits the native buildvm project.
    # Supply our own host-only target without replacing LuaJIT source code.
    buildvm = ENGINE / "Externals/LuaJIT-proj/HostBuildTools/buildvm/CMakeLists.txt"
    desired = (ROOT / "overlays/luajit-buildvm/CMakeLists.txt").read_text(encoding="utf-8")
    if buildvm.exists() and buildvm.read_text(encoding="utf-8") != desired:
        raise RuntimeError(f"Local modifications conflict: {buildvm}")
    writes.append((buildvm, desired))
    for dest, data in writes:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(data, encoding="utf-8", newline="\n")
    print("Dead Air local runtime overlay applied; no build started.")

if __name__ == "__main__":
    main()
