"""Report differing engine sources without merging or changing upstream files."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / ".upstream-work"
SUFFIXES = {".cpp", ".c", ".h", ".hpp", ".inl", ".cmake", ".lua", ".ltx"}

def inventory(tree):
    if not (tree / "src").is_dir():
        raise FileNotFoundError(f"Prepare source tree first: {tree}")
    result = {}
    for path in sorted((tree / "src").rglob("*")):
        if path.is_file() and not path.is_symlink() and (path.suffix.lower() in SUFFIXES or path.name == "CMakeLists.txt"):
            result[path.relative_to(tree).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result

def compare(base, other):
    common = base.keys() & other.keys()
    return {
        "identical": sorted(p for p in common if base[p] == other[p]),
        "modified": sorted(p for p in common if base[p] != other[p]),
        "reference_only": sorted(other.keys() - base.keys()),
        "platform_only": sorted(base.keys() - other.keys()),
    }

def main():
    base = inventory(WORK / "android")
    report = {name: compare(base, inventory(WORK / name)) for name in ("deadair", "refined")}
    path = WORK / "source-comparison.json"
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(path)
    for name, result in report.items():
        print(name, {key: len(value) for key, value in result.items()})

if __name__ == "__main__":
    main()
