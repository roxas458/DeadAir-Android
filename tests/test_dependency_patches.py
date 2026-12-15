import importlib.util
from pathlib import Path
import unittest

path = Path(__file__).resolve().parents[1] / "tools/reconcile_gamespy.py"
spec = importlib.util.spec_from_file_location("dependency_patches", path)
patches = importlib.util.module_from_spec(spec)
spec.loader.exec_module(patches)

class DependencyPatchTests(unittest.TestCase):
    def test_exact_application(self):
        section = ["@@ -2,2 +2,3 @@", " context", "-old", "+new", "+extra", ""]
        self.assertEqual(patches.apply_exact("header\ncontext\nold\nend\n", section),
                         "header\ncontext\nnew\nextra\nend\n")

    def test_context_mismatch(self):
        with self.assertRaises(ValueError):
            patches.apply_exact("header\nchanged\n", ["@@ -2 +2 @@", "-old", "+new", ""])

    def test_bad_count(self):
        with self.assertRaises(ValueError):
            patches.apply_exact("old\n", ["@@ -1 +1,2 @@", "-old", "+new", ""])

    def test_multiple_hunks(self):
        section = ["@@ -1 +1,2 @@", "-a", "+A", "+extra",
                   "@@ -3 +4 @@", "-c", "+C", ""]
        self.assertEqual(patches.apply_exact("a\nb\nc\n", section), "A\nextra\nb\nC\n")

if __name__ == "__main__":
    unittest.main()
