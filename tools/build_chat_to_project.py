"""Build and verify the Chat to Project upload from reviewed public sources."""
import argparse
from hashlib import sha256
import json
import re
from zipfile import ZipFile

from build_skill import ROOT, package, safe

SKILL = ROOT / "skills/chat-to-project"
FILE = ROOT / "chat-to-project/Chat-to-Project.md"
COPY = SKILL / "references/Chat-to-Project.md"
ARCHIVE = ROOT / "chat-to-project.zip"
RECORD = FILE.parent / "release.json"
SOURCES = ("SKILL.md", "agents/openai.yaml", "references/Decisions.md",
           "references/Retest.md", "references/Routes.md", "scripts/plan.py", "scripts/feedback.py")


def contents():
    result = {"chat-to-project/" + name: safe(SKILL / name).read_bytes() for name in SOURCES}
    result["chat-to-project/references/Chat-to-Project.md"] = safe(FILE).read_bytes()
    return result


def release_record(sources):
    """Index only the reviewed files for readers and installers."""
    heading = safe(FILE).read_text(encoding="utf-8").splitlines()[0]
    version = re.fullmatch(r"# Chat to Project · (\d+\.\d+\.\d+)", heading)
    if not version or heading not in sources["chat-to-project/SKILL.md"].decode().splitlines():
        raise ValueError("Version mismatch")
    info = {
        "name": "chat-to-project", "version": version[1], "license": "MIT",
        "repository": "https://github.com/lifeosgit/publication-factory",
        "summary": "Turn a conversation into a project brief, decisions, tasks and a handoff.",
        "examples": ["Review this thread", "What changed in the project?",
                     "Turn this conversation into a project"],
        "hosts": ["dot in ChatGPT", "ChatGPT Work", "Codex"],
        "install": "START.md", "skill": "skills/chat-to-project",
        "single_file": "chat-to-project/Chat-to-Project.md",
        "checks": "chat-to-project/TRY.md", "evidence": "chat-to-project/EVIDENCE.md",
        "feedback": "FEEDBACK.md", "archive": ARCHIVE.name,
        "archive_sha256": sha256(safe(ARCHIVE).read_bytes()).hexdigest(),
        "files_sha256": {name: sha256(value).hexdigest()
                         for name, value in sorted(sources.items())}
    }
    return (json.dumps(info, indent=2) + "\n").encode()


def check():
    sources = contents()
    if safe(COPY).read_bytes() != sources["chat-to-project/references/Chat-to-Project.md"]:
        raise ValueError("Refresh the embedded workflow")
    if safe(RECORD).read_bytes() != release_record(sources):
        raise ValueError("Refresh the Chat to Project release record")
    with ZipFile(safe(ARCHIVE)) as archive:
        if sorted(archive.namelist()) != sorted(sources) or archive.comment:
            raise ValueError("Unexpected entries in the Chat to Project package")
        for entry in archive.infolist():
            data = sources[entry.filename]
            if (entry.external_attr >> 16 != 0o100644 or entry.extra or entry.comment
                    or entry.file_size != len(data) or archive.read(entry) != data):
                raise ValueError(f"Rebuild {entry.filename}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    if not parser.parse_args().check:
        data = contents()
        safe(COPY).write_bytes(data["chat-to-project/references/Chat-to-Project.md"])
        safe(ARCHIVE).write_bytes(package(data))
        safe(RECORD).write_bytes(release_record(data))
    check()
    print("Chat to Project skill matches all eight reviewed files and the release record.")
