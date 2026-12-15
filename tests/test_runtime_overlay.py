import importlib.util
from pathlib import Path
import unittest

path = Path(__file__).resolve().parents[1] / "tools/apply_runtime.py"
spec = importlib.util.spec_from_file_location("apply_runtime", path)
runtime = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runtime)

class OverlayTests(unittest.TestCase):
    def test_exact_anchor(self):
        self.assertEqual(runtime.replace_once("abc", "b", "B"), "aBc")
        for text in ("abc", "xx"):
            with self.assertRaises(ValueError):
                runtime.replace_once(text, "x", "y")
    def test_application_id(self):
        self.assertIn("org.deadair.android.runtime", runtime.patch_gradle("applicationId 'org.openxray.android'\nversionCode 8\nversionName '0.8.0-alpha.1'"))
    def test_retail_start_requires_resources(self):
        source = '''    if (archiveMirror.size() == 1)
    {
        __android_log_write(ANDROID_LOG_WARN, LogTag,
            "Only one archive found; treating it as an incomplete installation");
    }
        return application.Run();'''
        result = runtime.patch_retail_start(source)
        self.assertIn("if (!hasArchives)", result)
        self.assertIn("return 23;", result)
        self.assertIn("Dead Air engine exit code", result)
        with self.assertRaises(ValueError):
            runtime.patch_retail_start("unexpected source")
    def test_version_consistency(self):
        version = (runtime.ROOT / "VERSION").read_text().strip()
        gradle = runtime.patch_gradle("applicationId 'org.openxray.android'\nversionCode 8\nversionName '0.8.0-alpha.1'")
        self.assertIn("versionName '" + version + "-dev'", gradle)
        self.assertIn(version + " DEV", (runtime.ROOT / "overlays/DeadAirLauncherActivity.java").read_text(encoding="utf-8"))
        self.assertIn("DeadAir-Android-" + version + "-runtime-debug.apk", (runtime.ROOT / ".github/workflows/android-arm64.yml").read_text())
    def test_manifest(self):
        self.assertIn(".DeadAirLauncherActivity", runtime.patch_manifest('android:name=".LauncherActivity"'))
    def test_app_label(self):
        self.assertIn("Dead Air Android", runtime.patch_strings('<string name="app_name">OpenXRdroid16</string>'))
    def test_shader_contract(self):
        sun = """normalize(vec3(constants.ambientAndSunDirectionX.a,
            constants.hemiAndSunDirectionY.a, constants.sunColorAndDirectionZ.a))"""
        source = "void main() { normalize(vertexNormal); " + sun + "; " + sun + "; }"
        result = runtime.patch_shader(source)
        self.assertIn("daSafeNormal(vertexNormal", result)
        self.assertEqual(result.count("daSafeNormal(vec3(constants"), 2)
        with self.assertRaises(ValueError):
            runtime.patch_shader("void main() {}")
    def test_alife_invalid_spawn(self):
        source = """    THROW2(vertex, "Invalid spawn id!");

    CSE_ALifeDynamicObject* spawn = smart_cast<CSE_ALifeDynamicObject*>(&vertex->data()->object());
    THROW(spawn);

    CSE_ALifeDynamicObject* object;"""
        result = runtime.patch_alife(source)
        self.assertIn("vertex == nullptr", result)
        self.assertIn("spawn == nullptr", result)
        self.assertEqual(result.count("return nullptr;"), 2)
        with self.assertRaises(ValueError):
            runtime.patch_alife("unexpected source")
    def test_luajit_host_flags(self):
        flag_args = '-DHOST_ACFLAGS="${HOST_ACFLAGS}"\n-DHOST_ALDFLAGS="${HOST_ALDFLAGS}"'
        source = (flag_args + '\nCOMMAND "${OPENXRAY_HOST_CMAKE_COMMAND}" --build ${MINILUA_BINARY_DIR} --config Release --verbose\n'
                  + flag_args + '\nCOMMAND "${OPENXRAY_HOST_CMAKE_COMMAND}" --build ${BUILDVM_BINARY_DIR} --config Release --verbose\n'
                  + '            "${CMAKE_CURRENT_SOURCE_DIR}/HostBuildTools/buildvm/CMakeLists.txt"\n    )')
        result = runtime.patch_luajit_cmake(source)
        self.assertEqual(result.count('"-DHOST_ACFLAGS=${HOST_ACFLAGS}"'), 2)
        self.assertEqual(result.count("VERBATIM"), 2)
        self.assertIn("HostBuildTools/minilua/CMakeLists.txt", result)
        with self.assertRaises(ValueError):
            runtime.patch_luajit_cmake("unexpected source")
    def test_buildvm_overlay_exists(self):
        cmake = (runtime.ROOT / "overlays/luajit-buildvm/CMakeLists.txt").read_text(encoding="utf-8")
        self.assertIn("add_executable(buildvm", cmake)
        for file in ("buildvm.c", "buildvm_asm.c", "buildvm_fold.c", "buildvm_lib.c", "buildvm_peobj.c"):
            self.assertIn("/host/" + file, cmake)
    def test_vulkan_mesh_rotation(self):
        source = """            renderer.SubmitWorldMesh(levelMesh, draw.firstIndex, draw.indexCount,
                draw.vertexOffset, &worldViewProjection._11, draw.texture,
                &Device.mFullTransform._11, model.texture, 0, 0, 0, 1.f, 8u | 16u);
        dynamicDraws.push_back(draw);
            draw.worldViewProjection, draw.texture, 0, 0, 0, 1.f,"""
        result = runtime.patch_render_device(source)
        self.assertIn("&worldViewProjection._11, rotation, draw.texture", result)
        self.assertIn("&Device.mFullTransform._11, nullptr, model.texture", result)
        self.assertIn("std::memcpy(draw.worldRotation, rotation", result)
        self.assertIn("draw.worldViewProjection, draw.worldRotation, draw.texture", result)
        with self.assertRaises(ValueError):
            runtime.patch_render_device("unexpected source")
    def test_gradle_memory(self):
        result = runtime.patch_gradle_properties("org.gradle.jvmargs=-Xmx4g -Dfile.encoding=UTF-8\norg.gradle.parallel=true")
        self.assertIn("-Xmx6g", result)
        self.assertIn("org.gradle.parallel=false", result)
    def test_warning_filter(self):
        result = runtime.patch_android_cmake('set(XRAY_USE_LUAJIT ON CACHE BOOL "" FORCE)')
        self.assertIn("-Wno-inconsistent-missing-override", result)
    def test_conflicting_application_id(self):
        with self.assertRaises(ValueError):
            runtime.patch_gradle("applicationId 'other.app'")

if __name__ == "__main__":
    unittest.main()
