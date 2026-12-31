"""Rebuild and check the offline Grant Radar release from explicit inputs."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_STORED

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "dot-grant-radar"
DOCS = ROOT / "grant-radar"
VERSION = "0.1.0"
FILES = {p: SKILL / p for p in ("SKILL.md", "references/WORKFLOW.md",
                                 "scripts/radar.py", "scripts/test_radar.py")}
FILES.update({"LICENSE": ROOT / "LICENSE"})
FILES.update({p: DOCS / p for p in ("README.md", "TRY.md", "BETA.md", "fixture-event.json",
                                     "fixture-case.json", "fixture-profile.json",
                                     "fixture-reconcile.json")})
OUTPUT = ROOT / "dot-grant-radar.zip"
MANIFEST = DOCS / "release.json"


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def check_archive(data):
    with TemporaryDirectory() as temp, ZipFile(BytesIO(data)) as archive:
        require(archive.testzip() is None and sorted(archive.namelist()) ==
                sorted("dot-grant-radar/" + n for n in FILES), "unexpected archive contents")
        archive.extractall(temp)
        home = Path(temp) / "dot-grant-radar"
        for name, path in FILES.items():
            require((home / name).read_bytes() == path.read_bytes(), "different bytes: " + name)

        def load(name):
            return json.loads((home / ("fixture-" + name + ".json")).read_bytes())

        def run(command, payload):
            result = subprocess.run([sys.executable, "-I", "-B", "scripts/radar.py", command],
                                    cwd=home, input=json.dumps(payload).encode(),
                                    stdout=subprocess.PIPE, check=True)
            return json.loads(result.stdout)

        case = load("case")
        require(run("freeze", load("profile"))["profile_digest"] == case["profile_digest"],
                "profile mismatch")
        result = run("propose", case)
        require(result["version"] == VERSION and result["state"] == "DRAFT"
                and result["selected"] == "guide" and not result["effects"]
                and not result["write"] and not result["submit"]
                and [r["score"] for r in result["comparisons"]] == [100, 0, 0], "first use failed")
        prior = run("propose", load("reconcile")["current_case"])
        require(prior["state"] == "HOLD" and prior["prior"] == "UNKNOWN_EFFECT", "unsafe retry")
        packet = load("event")
        returned = run("event", packet)
        require(returned["status"] == "DRAFT" and returned["effects"] == []
                and run("verify", {"packet": packet, "returned": returned})["status"] == "MATCH",
                "controller return mismatch")
        subprocess.run([sys.executable, "-B", "-m", "unittest", "test_radar.py"],
                       cwd=home / "scripts", check=True)


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--refresh", action="store_true", help="regenerate reviewed outputs")
    mode.add_argument("--check", action="store_true", help="verify the committed release")
    args = parser.parse_args()
    stream = BytesIO()
    with ZipFile(stream, "w", compression=ZIP_STORED) as archive:
        for name, path in sorted(FILES.items()):
            require(path.resolve() == path, "symlinks are excluded")
            info = ZipInfo("dot-grant-radar/" + name, (2020, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, path.read_bytes())
    data = stream.getvalue()
    check_archive(data)
    hashes = {p.relative_to(ROOT).as_posix(): sha256(p.read_bytes()).hexdigest()
              for p in [*FILES.values(), DOCS / "build.py"]}
    manifest = dict(name="dot-grant-radar", version=VERSION, license="MIT",
                    scope="offline assessment only", controller_contract="grant-radar/event-v2",
                    archive=OUTPUT.name, local_zip_sha256=sha256(data).hexdigest(), files_sha256=hashes)
    expected = (json.dumps(manifest, sort_keys=True, indent=2) + "\n").encode()
    if args.refresh:
        OUTPUT.write_bytes(data)
        MANIFEST.write_bytes(expected)
    require(MANIFEST.read_bytes() == expected and OUTPUT.read_bytes() == data,
            "release drift detected, review inputs before running --refresh")
    print(manifest["local_zip_sha256"], OUTPUT.name)


if __name__ == "__main__":
    main()
