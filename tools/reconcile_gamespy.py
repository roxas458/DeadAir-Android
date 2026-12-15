"""Apply the four upstream Android text patches exactly against pinned Git blobs.
The upstream patch contents are read from the pinned engine commit, not replaced.
No source is redistributed. Unknown or locally edited inputs fail closed.
"""
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / ".upstream-work/android"
PATCHES = (
    ("GameSpy", "3e434803d95c206c065c6172536b45c357bf3e21", "gamespy-android-threading.patch", {
        "src/GameSpy/common/linux/gsThreadLinux.c": "1b9f1afaad87f1cb45b65a93ca5ffa0a29b913c5"}),
    ("LuaJIT", "5a5cd82e435a7b08d61b4e0af887493d24d9eca1", "luajit-msvc-cross-arm.patch", {
        "src/lj_dispatch.h": "be7c410a09470a21155913abe442655480e02c94",
        "src/lj_ircall.h": "d467403e97ef16bd2180a1e7be0a2fe38e2ae6a4",
        "src/lj_jit.h": "03ed3ea02261b2ff5d14a27f9fd7a320c18ae680"}),
    ("luabind", "8da131b830f2615115c65438d48ac52cb9b7fa00", "luabind-android-lua-target.patch", {
        "src/CMakeLists.txt": "a467457a53a277cf59de854410cc2cb4bc04b239"}),
    ("xrLuaFix", "0e89050f39fc1e6b21b856ed8b7a3d68ff486ccb", "xrluafix-source-root.patch", {
        "CMakeLists.txt": "7cc06915f3f0e4d640eed584bf47f4ed1ccb2d5f"}),
)
HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")

def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args]).decode("utf-8").replace("\r\n", "\n")

def apply_exact(base, section):
    lines = base.split("\n")
    output = []
    cursor = 0
    hunks = 0
    i = 0
    while i < len(section):
        match = HUNK.match(section[i])
        if not match:
            i += 1
            continue
        start = int(match[1]) - 1
        old_count = int(match[2] or 1)
        new_count = int(match[4] or 1)
        if start < cursor or old_count == 0:
            raise ValueError("Unsupported or overlapping hunk")
        i += 1
        old, new = [], []
        while i < len(section) and not section[i].startswith("@@ "):
            line = section[i]
            if not line and i == len(section) - 1:
                i += 1
                break
            if not line or line[0] not in " +-":
                raise ValueError("Unexpected patch line: " + repr(line))
            if line[0] in " -":
                old.append(line[1:])
            if line[0] in " +":
                new.append(line[1:])
            i += 1
        if len(old) != old_count or len(new) != new_count:
            raise ValueError("Hunk length mismatch")
        if lines[start:start + old_count] != old:
            raise ValueError("Hunk context mismatch at line " + str(start + 1))
        output.extend(lines[cursor:start])
        output.extend(new)
        cursor = start + old_count
        hunks += 1
    if not hunks:
        raise ValueError("Missing hunks")
    output.extend(lines[cursor:])
    return "\n".join(output)

def main():
    writes = []
    for name, revision, patch_name, expected in PATCHES:
        sub = ENGINE / "Externals" / name
        actual = git(sub, "rev-parse", "HEAD").strip()
        if actual != revision:
            raise RuntimeError(f"{name}: unexpected revision {actual}")
        patch = git(ENGINE, "show", "HEAD:misc/android/patches/" + patch_name)
        sections = re.split(r"^diff --git ", patch, flags=re.MULTILINE)[1:]
        seen = set()
        for section in sections:
            lines = section.split("\n")
            old = next(line[6:] for line in lines if line.startswith("--- a/"))
            new = next(line[6:] for line in lines if line.startswith("+++ b/"))
            if old != new or old not in expected or old in seen:
                raise RuntimeError("Unexpected patched file: " + old)
            seen.add(old)
            if git(sub, "rev-parse", "HEAD:" + old).strip() != expected[old]:
                raise RuntimeError("Unexpected source blob: " + old)
            base = git(sub, "show", "HEAD:" + old)
            desired = apply_exact(base, lines)
            target = sub / old
            if target.read_text(encoding="utf-8") not in (base, desired):
                raise RuntimeError("Unexpected local changes: " + str(target))
            writes.append((target, desired))
        if seen != set(expected):
            raise RuntimeError("Incomplete patch: " + patch_name)
        print(f"Verified {name}: {len(seen)} source file(s)")

    # The upstream bootstrap otherwise invokes git apply again. Replace just
    # that invocation in the local copy, after checking the original blob.
    bootstrap_rel = "misc/android/bootstrap-sdk.ps1"
    base = git(ENGINE, "show", "HEAD:" + bootstrap_rel)
    anchor = "& (Join-Path $PSScriptRoot 'apply-submodule-patches.ps1') -RepositoryRoot $repositoryRoot"
    if base.count(anchor) != 1:
        raise RuntimeError("Bootstrap patch invocation changed")
    desired = base.replace(anchor, "# Android patches verified and applied by Dead Air build preparation.", 1)
    target = ENGINE / bootstrap_rel
    if target.read_text(encoding="utf-8") not in (base, desired):
        raise RuntimeError("Unexpected local bootstrap changes")
    writes.append((target, desired))
    for target, desired in writes:
        target.write_text(desired, encoding="utf-8", newline="\n")
        if target.read_text(encoding="utf-8") != desired:
            raise RuntimeError("Failed to verify written file " + str(target))
    print("All four Android patches verified and applied.")

if __name__ == "__main__":
    main()
