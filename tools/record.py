"""Record the exact approved package bytes after manual review."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def record():
    entries = {}
    for name in (ROOT / "PACKAGE.txt").read_text(encoding="utf-8").splitlines():
        path = ROOT / name
        if path.resolve() != path or not path.is_relative_to(ROOT) or not path.is_file():
            raise ValueError("Expected a regular local file")
        entries[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    (ROOT / "PACKAGE.sha256.json").write_bytes((json.dumps(entries, sort_keys=True, indent=2) + "\n").encode())


if __name__ == "__main__":
    record()
