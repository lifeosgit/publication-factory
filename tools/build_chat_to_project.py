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
           "references/Retest.md", "references/Routes.md", "references/Journal.md", "scripts/journal.py",
           "references/Discovery.md", "references/Project-Repair.md",
           "scripts/discover.py", "scripts/repair.py",
           "scripts/plan.py", "scripts/feedback.py", "references/Scope.md",
           "scripts/route.py", "scripts/preflight.py",
           "scripts/intake.py", "references/Intake.md",
           "scripts/maintenance.py", "references/Maintenance.md",
           "scripts/bridge.py", "scripts/delegation.py", "references/Controller.md",
           "scripts/pilot.py", "references/Pilot.md")


BUILDER = ROOT / "skills/dot-workflow-builder"
SECOND = ROOT / "dot-workflow-builder.zip"
PARTS = ("SKILL.md", "agents/openai.yaml", "references/Build.md", "scripts/build.py",
         "references/Dispatch.md", "scripts/dispatch.py", "scripts/delegation.py",
         "scripts/preflight.py")
DELIVERY = ROOT / "skills/dot-github-release"
THIRD = ROOT / "dot-github-release.zip"
GITHUB = ("SKILL.md", "agents/openai.yaml", "references/Delivery.md", "references/Checks.md",
          "scripts/preflight.py", "scripts/check.py", "scripts/snapshot.py", "scripts/delegation.py")


def delivery():
    return {DELIVERY.name + "/" + name: safe(DELIVERY / name).read_bytes() for name in GITHUB}


def companion():
    return {BUILDER.name + "/" + name: safe(BUILDER / name).read_bytes() for name in PARTS}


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
    files = companion()
    if "# Dot Workflow Builder · " + version[1] not in files[BUILDER.name + "/SKILL.md"].decode().splitlines():
        raise ValueError("Companion version mismatch")
    github = delivery()
    github_version = re.fullmatch(r"# Dot GitHub Release · (\d+\.\d+\.\d+)",
                                  github[DELIVERY.name + "/SKILL.md"].decode().splitlines()[5])
    if not github_version:
        raise ValueError("GitHub release specialist version mismatch")
    for folder in (DELIVERY, BUILDER):
        if safe(folder / "scripts/delegation.py").read_bytes() != sources[SKILL.name + "/scripts/delegation.py"]:
            raise ValueError("Refresh delegation.py from Chat to Project")
        if safe(folder / "scripts/preflight.py").read_bytes() != sources[SKILL.name + "/scripts/preflight.py"]:
            raise ValueError("Refresh preflight.py from Chat to Project")
    info = {
        "name": "chat-to-project", "version": version[1], "license": "MIT",
        "repository": "https://github.com/lifeosgit/publication-factory",
        "summary": "Sort a conversation across projects, reuse prior work and repair existing workflows.",
        "controller": "skills/chat-to-project/references/Controller.md",
        "pilot": "skills/chat-to-project/references/Pilot.md",
        "intake": "skills/chat-to-project/references/Intake.md",
        "maintenance": "skills/chat-to-project/references/Maintenance.md",
        "examples": ["Review this thread", "What changed in the project?",
                     "Turn this conversation into a project", "Repair this existing project"],
        "hosts": ["dot in ChatGPT", "ChatGPT Work", "Codex"],
        "install": "START.md", "skill": "skills/chat-to-project",
        "single_file": "chat-to-project/Chat-to-Project.md",
        "checks": "chat-to-project/TRY.md", "evidence": "chat-to-project/EVIDENCE.md",
        "discovery": "skills/chat-to-project/references/Discovery.md",
        "repair": "skills/chat-to-project/references/Project-Repair.md",
        "journal": "skills/chat-to-project/references/Journal.md",
        "feedback": "FEEDBACK.md", "archive": ARCHIVE.name,
        "scope": "skills/chat-to-project/references/Scope.md",
        "github_release": {
            "name": DELIVERY.name, "skill": "skills/" + DELIVERY.name,
            "version": github_version[1], "optional": True,
            "guide": "chat-to-project/GITHUB.md", "archive": THIRD.name,
            "archive_sha256": sha256(safe(THIRD).read_bytes()).hexdigest(),
            "files_sha256": {k: sha256(v).hexdigest() for k, v in sorted(github.items())}
        },
        "companion": {
            "name": BUILDER.name, "version": version[1], "skill": "skills/" + BUILDER.name,
            "summary": "Create a private skill draft from a recurring process with fictional tests.",
            "archive": SECOND.name,
            "archive_sha256": sha256(safe(SECOND).read_bytes()).hexdigest(),
            "files_sha256": {key: sha256(value).hexdigest() for key, value in sorted(files.items())}
        },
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
    check_zip(ARCHIVE, sources)
    check_zip(SECOND, companion())
    check_zip(THIRD, delivery())


def check_zip(path, sources):
    with ZipFile(safe(path)) as archive:
        if sorted(archive.namelist()) != sorted(sources) or archive.comment:
            raise ValueError("Unexpected package entries")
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
        safe(SECOND).write_bytes(package(companion()))
        safe(THIRD).write_bytes(package(delivery()))
        safe(RECORD).write_bytes(release_record(data))
    check()
    print("All three skill packages match their reviewed sources and release record.")
