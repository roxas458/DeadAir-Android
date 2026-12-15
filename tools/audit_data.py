"""Inventory a local, legally obtained Dead Air installation without modifying it."""
import argparse
from pathlib import Path
import json
from collections import Counter

def inventory(root):
    root = Path(root)
    if not root.is_dir():
        raise ValueError("Select the installation directory")
    counts = Counter()
    shader_extensions = {".vs", ".ps", ".h", ".hlsl", ".glsl", ".s", ".fx"}
    shaders = Counter()
    archives = []
    config = []
    for path in root.rglob("*"):
        if path.is_symlink() or not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        parts = rel.lower().split("/")
        suffix = path.suffix.lower()
        counts[suffix] += 1
        if suffix.startswith((".db", ".xdb")):
            archives.append({"path": rel, "bytes": path.stat().st_size})
        if parts[-1] in {"fsgame.ltx", "system.ltx", "game.ltx", "alife.ltx", "_g.script"}:
            config.append(rel)
        if "shaders" in parts and suffix in shader_extensions:
            shaders[suffix] += 1
    return {"extension_counts": dict(sorted(counts.items())), "archives": sorted(archives, key=lambda a: a["path"]),
            "loose_config_candidates": sorted(config), "loose_shader_types": dict(shaders),
            "limitations": "Filename inventory only; packed resources, Lua API and shader semantics are not validated."}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--out", type=Path, default=Path("build/data-audit.json"))
    args = parser.parse_args()
    result = inventory(args.root)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print(args.out)

if __name__ == "__main__":
    main()
