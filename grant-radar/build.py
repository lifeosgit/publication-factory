"""Build a deterministic self-contained fictional beta ZIP."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_STORED
ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "dot-grant-radar"
FILES = {str(p): SKILL / p for p in ("SKILL.md", "references/WORKFLOW.md", "scripts/radar.py", "scripts/test_radar.py")}
FILES.update({"LICENSE": ROOT / "LICENSE"})
FILES.update({n: ROOT / "grant-radar" / n for n in ("README.md","TRY.md","BETA.md","fixture-event.json","fixture-case.json","fixture-profile.json","fixture-reconcile.json")})
OUTPUT = ROOT / "grant-radar" / "dot-grant-radar-beta.zip"
with ZipFile(OUTPUT, "w", compression=ZIP_STORED) as z:
    for name, path in sorted(FILES.items()):
        content = path.read_bytes()
        info = ZipInfo("dot-grant-radar/" + name, (2020, 1, 1, 0, 0, 0))
        info.compress_type = ZIP_STORED
        info.external_attr = 0o644 << 16
        z.writestr(info, content)
        print(sha256(content).hexdigest(), name)
with ZipFile(OUTPUT) as z:
    assert z.testzip() is None
    assert set(z.namelist()) == {"dot-grant-radar/" + n for n in FILES}
print(sha256(OUTPUT.read_bytes()).hexdigest(), OUTPUT.name)
