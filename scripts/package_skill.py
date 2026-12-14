#!/usr/bin/env python3
"""Build offline Simulacra Agent Skill and ChatGPT plugin archives."""
from pathlib import Path
from validate_skill import REQUIRED
import argparse
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
def build_gemini(dest):
    """Package only the declarative skill files for Gemini import."""
    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for source in sorted(REQUIRED):
            target = "references/LICENSE.txt" if source == "references/LICENSE" else source
            if Path(target).suffix not in {".md", ".txt", ".json", ".yaml"} or "scripts" in Path(target).parts:
                raise ValueError(f"Unsupported Gemini file {source}")
            data = (ROOT / source).read_bytes()
            if source in {"SKILL.md", "LICENSE.md"}:
                data = data.replace(b"references/LICENSE", b"references/LICENSE.txt")
            if source == "UPSTREAM.md":
                data += b"\nThe Gemini archive stores LICENSE as references/LICENSE.txt.\n"
            archive.writestr("simulacra/" + target, data)
    with zipfile.ZipFile(dest) as archive:
        assert archive.testzip() is None
        assert "simulacra/SKILL.md" in archive.namelist()
        assert archive.read("simulacra/references/LICENSE.txt") == (ROOT / "references/LICENSE").read_bytes()
    print(f"Built {dest} ({len(REQUIRED)} files)")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    subprocess.run([sys.executable, str(ROOT / "scripts" / "validate_skill.py")], check=True)
    files = [ROOT / rel for rel in sorted(REQUIRED + ["scripts/validate_skill.py", "scripts/package_skill.py"])]
    args.output.mkdir(parents=True, exist_ok=True)
    build_gemini(args.output / "simulacra-gemini.zip")
    formats = [
        ("simulacra.skill", "simulacra/"),
        ("simulacra.zip", "simulacra/"),
        ("simulacra-chatgpt.zip", "skills/simulacra/"),
    ]
    for filename, prefix in formats:
        dest = args.output / filename
        with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
            for path in files:
                zf.write(path, prefix + path.relative_to(ROOT).as_posix())
        with zipfile.ZipFile(dest) as zf:
            assert zf.testzip() is None
            assert prefix + "SKILL.md" in zf.namelist()
            assert prefix + "references/CognitivePipeline.md" in zf.namelist()
        print(f"Built {dest} ({dest.stat().st_size:,} bytes, {len(files)} files)")
if __name__ == "__main__":
    main()
