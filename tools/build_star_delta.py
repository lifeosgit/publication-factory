"""Build the standalone Star Delta source archive from an explicit file list."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
NAME = "dot-star-delta-0.1.0"
FILES = ("LICENSE", "blood/README.md", "blood/after.json", "blood/before.json",
         "blood/browser_smoke.py", "blood/compare.py", "blood/main.blood",
         "blood/package.blood", "blood/test_delta.py")


def build(target):
    files = {name: (ROOT / name).read_bytes() for name in FILES}
    files["SHA256SUMS"] = "".join(
        f"{sha256(data).hexdigest()}  {name}\n" for name, data in files.items()
    ).encode("ascii")
    with ZipFile(target, "w") as archive:
        for name, data in files.items():
            entry = ZipInfo(f"{NAME}/{name}")
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data)


if __name__ == "__main__":
    path = Path(NAME + ".zip")
    build(path)
    print(sha256(path.read_bytes()).hexdigest(), path)
