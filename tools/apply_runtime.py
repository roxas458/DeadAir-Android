"""Apply a small, reviewable Dead Air overlay to the pinned local Android tree."""
from pathlib import Path
import json
import subprocess

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / ".upstream-work/android"
HOST = Path("android/app/src/main/cpp/android_main.cpp")
GRADLE = Path("android/app/build.gradle")

def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Expected exactly one upstream anchor: {old[:100]!r}")
    return text.replace(old, new, 1)

def patch_host(text):
    text = replace_once(text, '#include <SDL.h>', '#include <SDL.h>\n#include <filesystem>\n#include <fstream>')
    text = replace_once(text, '    if (layout.gameRoot.empty())', '    if (bestFsgame.empty() && layout.gameRoot.empty())')
    text = replace_once(text, '    layout.flavor = flavor;', '    // This variant targets Dead Air, based on the CoP engine ABI.\n    layout.flavor = GameFlavor::CallOfPripyat;')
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
    return text

def patch_gradle(text):
    return replace_once(text, "applicationId 'org.openxray.android'", "applicationId 'org.deadair.android.runtime'")

def original(path, revision):
    return subprocess.check_output(["git", "-C", str(ENGINE), "show", f"{revision}:{path.as_posix()}"]).decode("utf-8")

def main():
    lock = json.loads((ROOT / "upstreams.lock.json").read_text())
    rev = next(p["revision"] for p in lock["projects"] if p["id"] == "android")
    head = subprocess.check_output(["git", "-C", str(ENGINE), "rev-parse", "HEAD"], text=True).strip()
    if head != rev:
        raise RuntimeError("Unexpected upstream HEAD")
    modifications = [(HOST, patch_host), (GRADLE, patch_gradle)]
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
    for dest, data in writes:
        dest.write_text(data, encoding="utf-8", newline="\n")
    print("Dead Air local runtime overlay applied; no build started.")

if __name__ == "__main__":
    main()
