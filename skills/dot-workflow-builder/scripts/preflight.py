"""Compare local workflow files with a separately obtained release record on stdin."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

REPO = "https://github.com/lifeosgit/publication-factory"
INDEX = {"chat-to-project": None, "dot-workflow-builder": "companion",
         "dot-github-release": "github_release"}
VERSION = r"[0-9]{1,5}\.[0-9]{1,5}\.[0-9]{1,5}"


def require(ok):
    if not ok:
        raise ValueError()


def unique(pairs):
    require(len(pairs) == len(dict(pairs)))
    return dict(pairs)


def check(folder, raw):
    require(len(raw) <= 262144)
    entry = folder / "SKILL.md"
    require(entry.is_file() and not entry.is_symlink())
    lines = entry.read_text("utf-8").splitlines()
    name = lines[1].removeprefix("name: ")
    require(lines[0] == lines[3] == "---" and lines[1] == "name: " + name and name in INDEX)
    loaded = lines[5].split(" · ")[-1]
    require(lines[5].startswith("# ") and re.fullmatch(VERSION, loaded))
    result = dict(package=name, local=loaded, reference=None, comparison="unverified",
                  checked=0, activation_proven=False)
    if not raw.strip():
        return result
    record = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
    require(record["repository"] == REPO and record["name"] == "chat-to-project")
    ref = record[INDEX[name]] if INDEX[name] else record
    require(ref["name"] == name and ref["skill"] == "skills/" + name)
    require(re.fullmatch(VERSION, ref["version"]))
    result["reference"] = ref["version"]
    hashes = ref["files_sha256"]
    require(isinstance(hashes, dict) and 3 <= len(hashes) <= 128)
    launcher = name + "/agents/openai.yaml"
    require({name + "/SKILL.md", name + "/scripts/preflight.py", launcher} <= hashes.keys())
    require(all(re.fullmatch("[0-9a-f]{64}", h) for h in hashes.values()))
    # Compare fixed workflow directories only. Never open paths from the input.
    paths = [entry]
    for sub in ("scripts", "references"):
        root = folder / sub
        require(not root.is_symlink() and root.is_dir())
        for item in root.iterdir():
            require(not item.is_symlink())
            if item.name == "__pycache__" and item.is_dir():
                continue
            require(item.is_file() and item.stat().st_size <= 1048576)
            paths.append(item)
    actual = {name + "/" + p.relative_to(folder).as_posix(): sha256(p.read_bytes()).hexdigest()
              for p in paths}
    expected = {k: v for k, v in hashes.items() if k != launcher}
    match = loaded == ref["version"] and actual == expected
    result.update(checked=len(actual), comparison="workflow-match" if match else "mismatch")
    return result


if __name__ == "__main__":
    try:
        receipt = check(Path(__file__).resolve().parents[1], sys.stdin.buffer.read(262145))
    except (ValueError, KeyError, TypeError, IndexError, RecursionError, OSError):
        sys.exit("Cannot verify this package. Inspect its source and release record.")
    print(json.dumps(receipt, sort_keys=True))
    sys.exit(0 if receipt["comparison"] == "workflow-match" else 2)
