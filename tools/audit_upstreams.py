"""Fetch reference sources locally and inventory portability markers; no build or publication."""
from pathlib import Path
import json
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / ".upstream-audit"
REPOS = {
    "dead-air-x64": "https://github.com/DeadAir-x64/DeadAir-Engine-x64-OpenSource.git",
    "refined": "https://github.com/MMadmer/Dead-Air-Refined.git",
    "android-port": "https://github.com/rolipayr15/OpenXray16-Android-Port.git",
    "openxray": "https://github.com/OpenXRay/xray-16.git",
}
PATTERNS = {
    "win32": r"(?i)windows\.h|\bWinMain\b|\bCreateFile[AW]?\b",
    "graphics": r"(?i)\bd3d(?:9|11|12)\b|\bdxgi\b|\bvulkan\b",
    "dynamic_loading": r"\b(?:LoadLibrary[AW]?|GetProcAddress|dlopen|dlsym)\b",
    "architecture": r"(?i)\b(?:__asm|__m128|_mm_\w+|__aarch64__|__ARM_NEON)\b",
}
def git(*args):
    return subprocess.check_output(["git", *map(str, args)], text=True).strip()

def main():
    OUT.mkdir(exist_ok=True)
    report = {}
    for name, url in REPOS.items():
        dest = OUT / name
        if not dest.exists():
            git("clone", "--depth", "1", "--no-tags", url, dest)
        if git("-C", dest, "remote", "get-url", "origin") != url:
            raise RuntimeError(f"Unexpected origin: {dest}")
        counts = {key: 0 for key in PATTERNS}
        files = []
        for path in dest.rglob("*"):
            if ".git" in path.relative_to(dest).parts or not path.is_file() or path.is_symlink():
                continue
            if path.suffix.lower() not in {".h", ".hpp", ".c", ".cc", ".cpp", ".inl"}:
                continue
            if path.stat().st_size > 2_000_000:
                continue
            data = path.read_text(encoding="utf-8", errors="replace")
            found = [key for key, pattern in PATTERNS.items() if re.search(pattern, data)]
            for key in found:
                counts[key] += 1
            if found:
                files.append({"path": path.relative_to(dest).as_posix(), "markers": found})
        report[name] = {"url": url, "commit": git("-C", dest, "rev-parse", "HEAD"),
                        "file_counts": counts, "matches": files}
    (OUT / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(OUT / "report.json")

if __name__ == "__main__":
    main()
