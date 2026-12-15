"""Extract a bounded, deduplicated error summary from a Gradle/native build log."""
from pathlib import Path
import re
import sys

ERROR = re.compile(r"\berror:|fatal error|\berror C\d+|\berror LNK\d+|undefined reference|undefined symbol|CMake Error|OutOfMemoryError|Execution failed for task|^FAILED:|^BUILD FAILED", re.I)
ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")

def main():
    source = Path(sys.argv[1])
    target = Path(sys.argv[2])
    if not source.exists():
        return
    seen = set()
    with source.open(encoding="utf-8-sig", errors="replace") as stream:
        for line in stream:
            line = ANSI.sub("", line).strip().removeprefix("C/C++: ")
            if not ERROR.search(line) or line in seen:
                continue
            seen.add(line[:2000])
            if len(seen) >= 100:
                break
    report = "\n".join(sorted(seen)) or "No matching compiler errors found; consult full log."
    target.write_text(report + "\n", encoding="utf-8")
    print(report)

if __name__ == "__main__":
    main()
