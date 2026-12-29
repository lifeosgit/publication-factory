"""Build a single dot attachment from the reviewed, editable source files."""
from pathlib import Path
import argparse
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / 'Publication-Factory.md'
VERSION = '0.2.1'


def reviewed(root):
    allowed = (root / 'PACKAGE.txt').read_text(encoding='utf-8').splitlines()
    hashes = json.loads((root / 'PACKAGE.sha256.json').read_bytes())
    if len(allowed) != len(set(allowed)) or set(allowed) != set(hashes):
        raise ValueError('Invalid package manifest')
    entries = {}
    for name in allowed:
        path = root / name
        if not path.is_relative_to(root) or path.resolve() != path or not path.is_file():
            raise ValueError('Expected a regular local file')
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != hashes[name]:
            raise ValueError(f'Review the changed input before building: {name}')
        entries[name] = data.decode('utf-8-sig')
    return entries


def build(root=ROOT):
    entries = reviewed(root)
    sections = ['SKILL.md', 'QUICKSTART.md', 'INSTALL.md', 'playbooks/distribution.md',
                'playbooks/profiles.md', 'playbooks/operations.md',
                'playbooks/channels/index.md']
    sections.extend(sorted(k for k in entries if k.startswith('playbooks/channels/') and k not in sections))
    sections.extend(sorted(k for k in entries if k.startswith('templates/')))
    sections.extend(['playbooks/rehearsal.md', 'examples/demo/BRIEF.md', 'HANDOFF.md',
                     'contract/handoff.schema.json', 'contract/publication.schema.json',
                     'NOTICE.md'])
    pieces = [f"""# Publication Factory · {VERSION}

For your dot in ChatGPT. Created by Maksym Babii, an independent maintainer.

Follow the owner's request. If no task was given, offer the Fold & Field demo or a new shop note. Use the note path by default. Do not run every workflow. Reply in the user's language. Use only the owner's own facts for real jobs. No live actions.

**Start** · Run the Fold & Field demo. Give me a Facebook Page draft and a Telegram draft. List unsupported claims. Keep everything in preview.

**Русский** · Покажи пример Fold & Field на русском. Подготовь два черновика и назови неподтверждённые факты. Ничего не публикуй.

**Українська** · Покажи приклад Fold & Field українською. Підготуй дві чернетки й познач непідтверджені дані. Нічого не публікуй.

This file includes the named sections below. References to the repository, Python, example JSON records or sample assets are for maintainers. Those resources are separate and are unnecessary for ordinary drafts. An example is never a record of real review. Do not retrieve or execute missing material automatically.
"""]
    for key in sections:
        text = entries[key].strip()
        if key == 'SKILL.md':
            text = text.split('---', 2)[-1].strip()
        text = re.sub(r'\[([^\]]+)\]\((?!https?://)([^)]+)\)', r'\1 (`\2`)', text)
        if key.endswith(('.csv', '.json')):
            text = '```' + key.rsplit('.', 1)[-1] + '\n' + text + '\n```'
        pieces.append(f'## Section · {key}\n\n{text}')
    if 'LICENSE' in entries:
        pieces.append('## License\n\n' + entries['LICENSE'].strip())
    return ('\n\n---\n\n'.join(pieces) + '\n').encode('utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Compare against the committed attachment')
    args = parser.parse_args()
    data = build()
    if args.check:
        if not TARGET.exists() or TARGET.read_bytes() != data:
            parser.error('The dot attachment needs rebuilding')
    else:
        if TARGET.is_symlink():
            parser.error('The destination must be a regular file')
        TARGET.write_bytes(data)
    print(hashlib.sha256(data).hexdigest(), TARGET.name)
