"""Stage selected Dot skills from a trusted local checkout. No download or activation."""
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import re
import stat
import sys
from zipfile import BadZipFile, ZipFile
from zlib import error as ZipError

ROOT = Path(__file__).resolve().parents[1]
SECTIONS = {"chat-to-project": None, "dot-workflow-builder": "companion",
            "dot-github-release": "github_release"}
TREASURE_FILES = ("SKILL.md", "references/Treasures.md", "references/Weekly.md",
                  "scripts/feedback.py")


def require(ok):
    if not ok:
        raise ValueError("verification failed")


def source(path):
    require(path.resolve() == path and path.is_file() and path.stat().st_size <= 4 * 1024**2)
    return path.read_bytes()


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs))
    return result


def verified(name):
    """Check the complete selected archive before using any bytes."""
    raw = source(ROOT / (name + ".zip"))
    digest = sha256(raw).hexdigest()
    if name == "treasures":
        hashes = {f"treasures/{key}": None for key in TREASURE_FILES}
    else:
        record = json.loads(source(ROOT / "chat-to-project/release.json"), object_pairs_hook=unique)
        require(record["repository"] == "https://github.com/lifeosgit/publication-factory")
        if SECTIONS[name]:
            record = record[SECTIONS[name]]
        require((record["name"], record["skill"], record["archive"], record["archive_sha256"])
                == (name, "skills/" + name, name + ".zip", digest))
        hashes, version = record["files_sha256"], record["version"]
        require(isinstance(hashes, dict) and re.fullmatch(r"\d+\.\d+\.\d+", version))
    files = {}
    with ZipFile(BytesIO(raw)) as package:
        require(not package.comment and sorted(package.namelist()) == sorted(hashes))
        require(len({p.casefold() for p in hashes}) == len(hashes))
        for entry in package.infolist():
            key = entry.filename
            require(re.fullmatch(name + r"/(?:(?:agents|references|scripts)/)?[\w-]+\.\w+", key,
                                 re.ASCII))
            data = source(ROOT / "skills" / key)
            require(entry.orig_filename == key and entry.external_attr >> 16 == 0o100644
                    and not entry.extra and not entry.comment and entry.file_size == len(data)
                    and package.read(entry) == data)
            if name != "treasures":
                require(sha256(data).hexdigest() == hashes[key])
            files[key] = data

    skill = files[name + "/SKILL.md"].decode("utf-8")
    require(skill.startswith("---\nname: " + name + "\n"))
    if name == "treasures":
        require(files["treasures/references/Treasures.md"] == source(ROOT / "Treasures.md"))
        version = re.search(r"^# Treasures (\d+\.\d+\.\d+)$", skill, re.M)[1]
    else:
        require(re.search(r"^# [^\n]+ · " + re.escape(version) + "$", skill, re.M))
    return files, dict(name=name, version=version, archive_sha256=digest, files=len(files))


def directory(path):
    info = path.lstat()
    require(stat.S_ISDIR(info.st_mode) and info.st_uid == os.getuid()
            and stat.S_IMODE(info.st_mode) == 0o700)


def readback(folder, files):
    """Reject missing, extra, changed or linked entries, including empty directories."""
    children = {}
    for key in files:
        path = folder / key
        while path != folder:
            children.setdefault(path.parent, set()).add(path.name)
            path = path.parent
    for path in sorted(children, key=lambda p: len(p.parts)):
        directory(path)
        require({p.name for p in path.iterdir()} == children[path])
    for key, expected in files.items():
        path = folder / key
        info = path.lstat()
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_uid == os.getuid()
                and stat.S_IMODE(info.st_mode) == 0o600 and info.st_size == len(expected)
                and path.read_bytes() == expected)


def stage(folder, names):
    require(os.name == "posix" and names and len(set(names)) == len(names))
    require(set(names) <= set(SECTIONS) | {"treasures"})
    require(folder.is_absolute() and folder == folder.resolve() and not folder.is_relative_to(ROOT))
    directory(folder.parent)
    files, packages = {}, []
    for name in sorted(names):
        entries, receipt = verified(name)
        files.update(entries)
        packages.append(receipt)

    # Reserve once. A repeat can only inspect the entire original selection.
    try:
        folder.mkdir(mode=0o700)
    except FileExistsError:
        status = "REUSED"
    else:
        status = "STAGED"
        for name in names:
            (folder / name).mkdir(mode=0o700)
        for key, data in files.items():
            target = folder / key
            if target.parent.parent != folder:
                target.parent.mkdir(mode=0o700, exist_ok=True)
            fd = os.open(target, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            with os.fdopen(fd, "wb") as output:
                output.write(data)
    readback(folder, files)
    return dict(status=status, packages=packages, activated=False)


if __name__ == "__main__":
    try:
        require(len(sys.argv) >= 3)
        result = stage(Path(sys.argv[1]), sys.argv[2:])
    except (ValueError, TypeError, KeyError, OSError, BadZipFile, ZipError, RuntimeError, EOFError):
        print(json.dumps(dict(status="HOLD", activated=False,
                              next_action="check-selection-source-and-private-destination")))
        sys.exit(2)
    print(json.dumps(result, sort_keys=True))
