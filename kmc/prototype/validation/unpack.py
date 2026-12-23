"""Restore the archived validation run logs and ME files without running a simulation."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parent
ARCHIVES = ROOT / "archives"
MEMBER = re.compile(
    r"clocks/[a-z0-9]+\.me|runs/[a-z0-9]+_n(?:32|48|64)_s70[1-6]\."
    r"(?:done\.json|(?:atoms|edges|events|frames|progress|stats)\.csv)"
)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def restore(check_only=False):
    if ARCHIVES.is_symlink():
        raise ValueError("Refusing a link in place of archives/")
    manifest = json.loads((ARCHIVES / "manifest.json").read_text(encoding="utf-8"))
    seen = set()
    missing = set()
    for name, group in manifest.items():
        if not re.fullmatch(r"[a-z0-9-]+\.tar\.xz", name):
            raise ValueError(f"Unexpected archive name: {name}")
        archive = ARCHIVES / name
        if archive.is_symlink() or digest(archive) != group["sha256"]:
            raise ValueError(f"Check the downloaded archive: {name}")
        for key, (size, sha) in group["files"].items():
            if not MEMBER.fullmatch(key) or key in seen:
                raise ValueError(f"Unexpected or duplicate path: {key}")
            seen.add(key)
            path = ROOT / key
            if path.parent.is_symlink() or path.is_symlink():
                raise ValueError(f"Refusing to follow a link: {key}")
            if not path.exists():
                missing.add(key)
            elif not path.is_file() or path.stat().st_size != size or digest(path) != sha:
                raise ValueError(f"Local data differ from the archive, leaving them intact: {key}")
    if len(seen) != 383 or sum(k.endswith(".done.json") for k in seen) != 58:
        raise ValueError("Incomplete manifest")
    if check_only and missing:
        raise ValueError(f"{len(missing)} files missing. Run unpack.py without --check to restore them.")
    for name, group in manifest.items():
        files = group["files"]
        if missing.isdisjoint(files):
            continue
        remaining = set(files)
        with tarfile.open(ARCHIVES / name, "r|xz") as tar:
            for entry in tar:
                key = entry.name
                if key not in remaining or not entry.isfile() or entry.size != files[key][0]:
                    raise ValueError(f"Unexpected member in {name}: {key}")
                remaining.remove(key)
                if key not in missing:
                    continue
                path = ROOT / key
                path.parent.mkdir(exist_ok=True)
                # Ignore tar permissions and ownership. Publish only a complete, verified file.
                with tempfile.TemporaryDirectory(dir=path.parent) as temp:
                    candidate = Path(temp) / "data"
                    with tar.extractfile(entry) as src, candidate.open("xb") as dst:
                        shutil.copyfileobj(src, dst, 1 << 20)
                    if digest(candidate) != files[key][1]:
                        raise ValueError(f"SHA-256 mismatch: {key}")
                    path.hardlink_to(candidate)
        if remaining:
            raise ValueError(f"Missing members in {name}: {sorted(remaining)}")
    print(f"Verified {len(manifest)} archives and {len(seen)} raw files. Restored {len(missing)}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify existing files without writing.")
    try:
        restore(parser.parse_args().check)
    except (OSError, ValueError, tarfile.TarError) as error:
        raise SystemExit(str(error)) from error
