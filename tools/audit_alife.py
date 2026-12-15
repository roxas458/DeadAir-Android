"""Compare A-Life Lua registration names in the locally prepared pinned engine trees."""
from collections import Counter
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
REL = Path("src/xrGame/alife_simulator_script.cpp")

def bindings(source):
    return Counter(re.findall(r'\.def\s*\(\s*"([^"]+)"', source))

def main():
    work = ROOT / ".upstream-work"
    android = bindings((work / "android" / REL).read_text(encoding="utf-8", errors="replace"))
    dead_air = bindings((work / "deadair" / REL).read_text(encoding="utf-8", errors="replace"))
    report = {
        "android_registration_count": sum(android.values()),
        "deadair_registration_count": sum(dead_air.values()),
        "missing_or_fewer_in_android": dict(dead_air - android),
        "additional_in_android": dict(android - dead_air),
        "limitations": "Textual .def inventory only; does not prove signatures, semantics, save compatibility or runtime behavior."
    }
    out = ROOT / "build" / "alife-api-audit.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(out)

if __name__ == "__main__":
    main()
