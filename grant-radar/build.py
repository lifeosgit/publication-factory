"""Create a deterministic local Skill ZIP from the reviewed source folder."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "dot-grant-radar"
FILES = ("SKILL.md", "references/WORKFLOW.md", "scripts/radar.py", "scripts/test_radar.py")
OUTPUT = ROOT / "grant-radar" / "dot-grant-radar-beta.zip"
with ZipFile(OUTPUT, "w", compression=ZIP_DEFLATED) as z:
    for name in sorted(FILES):
        content = (SKILL / name).read_bytes()
        info = ZipInfo("dot-grant-radar/" + name, (2020, 1, 1, 0, 0, 0))
        info.compress_type = ZIP_DEFLATED
        info.external_attr = 0o644 << 16
        z.writestr(info, content)
        print(sha256(content).hexdigest(), name)
print(sha256(OUTPUT.read_bytes()).hexdigest(), OUTPUT.name)
