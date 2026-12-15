"""Prepare pinned local upstream trees. No source publication, patching or compilation."""
import argparse
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / ".upstream-work"

def git(*args):
    return subprocess.check_output(["git", *map(str, args)], text=True).strip()

def prepare(project):
    name, url, revision = (project[k] for k in ("id", "url", "revision"))
    if not re.fullmatch(r"[a-z0-9-]+", name) or not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("Invalid locked project")
    dest = WORK / name
    if not dest.exists():
        dest.mkdir()
        git("-C", dest, "init")
        git("-C", dest, "remote", "add", "origin", url)
    if git("-C", dest, "remote", "get-url", "origin") != url:
        raise RuntimeError(f"Unexpected origin: {dest}")
    if git("-C", dest, "status", "--porcelain", "--ignore-submodules=none"):
        raise RuntimeError(f"Local changes found: {dest}; preserve or commit them first")
    try:
        git("-C", dest, "cat-file", "-e", revision + "^{commit}")
    except subprocess.CalledProcessError:
        git("-C", dest, "fetch", "--depth=1", "--no-tags", "origin", revision)
    git("-C", dest, "checkout", "--detach", revision)
    if git("-C", dest, "rev-parse", "HEAD") != revision:
        raise RuntimeError("Revision mismatch")
    if project["recursive"]:
        git("-C", dest, "submodule", "update", "--init", "--recursive")
    return dest

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--accept-upstream-terms", action="store_true",
                        help="Confirm you reviewed applicable upstream terms for local use")
    parser.add_argument("--platform-only", action="store_true")
    args = parser.parse_args()
    if not args.accept_upstream_terms:
        parser.error("Review THIRD_PARTY_NOTICES.md and upstream license files first")
    WORK.mkdir(exist_ok=True)
    projects = json.loads((ROOT / "upstreams.lock.json").read_text())["projects"]
    for project in projects:
        if not args.platform_only or project["id"] == "android":
            print(prepare(project))
    print("Local source preparation finished; no build was started.")

if __name__ == "__main__":
    main()
