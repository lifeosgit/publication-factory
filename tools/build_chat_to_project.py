"""Build and verify the Chat to Project upload from reviewed public sources."""
import argparse
from zipfile import ZipFile

from build_skill import ROOT, package, safe

SKILL = ROOT / "skills/chat-to-project"
FILE = ROOT / "chat-to-project/Chat-to-Project.md"
COPY = SKILL / "references/Chat-to-Project.md"
ARCHIVE = ROOT / "chat-to-project.zip"
SOURCES = ("SKILL.md", "agents/openai.yaml", "references/Decisions.md",
           "references/Retest.md", "references/Routes.md", "scripts/plan.py")


def contents():
    result = {"chat-to-project/" + name: safe(SKILL / name).read_bytes() for name in SOURCES}
    result["chat-to-project/references/Chat-to-Project.md"] = safe(FILE).read_bytes()
    return result


def check():
    sources = contents()
    if safe(COPY).read_bytes() != sources["chat-to-project/references/Chat-to-Project.md"]:
        raise ValueError("Refresh the embedded workflow")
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
    check()
    print("Chat to Project skill matches all seven reviewed files.")
