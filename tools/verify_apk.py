"""Check the real runtime APK for required ARM64 ELF libraries and record its digest."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import zipfile

def verify(path):
    with zipfile.ZipFile(path) as archive:
        members = archive.namelist()
        if len(set(members)) != len(members):
            raise ValueError("Duplicate APK entries")
        if "AndroidManifest.xml" not in members or not any(n.startswith("classes") and n.endswith(".dex") for n in members):
            raise ValueError("Missing APK manifest or DEX")
        libs = sorted(n for n in members if n.startswith("lib/") and n.endswith(".so"))
        for name in ("libmain.so", "libSDL2.so"):
            if "lib/arm64-v8a/" + name not in libs:
                raise ValueError("Missing ARM64 runtime: " + name)
        if not any(n.rsplit("/", 1)[-1].lower().startswith("libopenal") for n in libs):
            raise ValueError("Missing shared OpenAL runtime")
        for name in libs:
            if not name.startswith("lib/arm64-v8a/"):
                raise ValueError("Unexpected ABI: " + name)
            with archive.open(name) as stream:
                header = stream.read(64)
            if len(header) < 64 or header[:6] != b"\x7fELF\x02\x01" or struct.unpack_from("<H", header, 18)[0] != 183:
                raise ValueError("Not a little-endian AArch64 ELF: " + name)
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return {"apk": path.name, "bytes": path.stat().st_size, "sha256": digest.hexdigest(),
            "abi": "arm64-v8a", "native_libraries": libs,
            "limitations": "Packaging validation only; no device execution or gameplay validation."}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk", type=Path)
    parser.add_argument("--out", type=Path, default=Path("build/apk-validation.json"))
    args = parser.parse_args()
    report = verify(args.apk)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
