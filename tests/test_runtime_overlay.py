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
    def test_conflicting_application_id(self):
        with self.assertRaises(ValueError):
            runtime.patch_gradle("applicationId 'other.app'")

if __name__ == "__main__":
    unittest.main()
