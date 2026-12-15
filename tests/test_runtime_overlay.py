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
        self.assertIn("org.deadair.android.runtime", runtime.patch_gradle("applicationId 'org.openxray.android'"))
    def test_conflicting_application_id(self):
        with self.assertRaises(ValueError):
            runtime.patch_gradle("applicationId 'other.app'")

if __name__ == "__main__":
    unittest.main()
