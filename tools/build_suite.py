"""Build all four Treasures attachments from a fixed, reviewed set of sources."""
import argparse
import hashlib
from pathlib import Path
import re

from package import ROOT, reviewed

COMMON = ('modules/RUN.md',)
RESEARCH = ('modules/research/WORKFLOW.md', 'modules/research/CATEGORIES.md',
            'modules/research/OPERATIONS.md')
CONTENT = ('modules/content/WORKFLOW.md',)
PUBLISH = ('modules/publication/WORKFLOW.md', 'modules/publication/SELLER.md',
           'playbooks/distribution.md', 'playbooks/profiles.md',
           'playbooks/operations.md', 'playbooks/channels/index.md')
END = ('examples/treasures/DEMO.md', 'LICENSE')
MODULES = {
    'Research': RESEARCH,
    'Content': CONTENT,
    'Publication': PUBLISH,
}


def attachments(root=ROOT):
    entries = reviewed(root)
    cards = sorted(key for key in entries if key.startswith('playbooks/channels/')
                   and key.endswith('.md') and key not in PUBLISH)
    forms = sorted(key for key in entries if key.startswith('templates/'))
    extra = tuple(cards + forms + ['HANDOFF.md'])
    result = {}
    for label, parts in [('Treasures', RESEARCH + CONTENT + PUBLISH), *MODULES.items()]:
        full = label == 'Treasures'
        name = 'Treasures.md' if full else f'setups/{label}-Factory.md'
        title = 'Treasures' if full else label + ' Factory'
        scope = ('Use Research, Content and Publication together for one find.'
                 if full else f'Use {title} alone. Return its record and stop.')
        sections = [f'# {title} · 0.4.0 · for your dot in ChatGPT\n\n'
                    f'{scope} Use English throughout. Start with a photo, a note, '
                    'or “Run the owl exercise”. Keep all results in private preview.\n\n'
                    'Independent project by Maksym Babii. Instructions and forms are embedded. '
                    'Repository files and optional Python tools are for contributors. '
                    'Never download or execute them automatically.']
        keys = COMMON + parts + (extra if PUBLISH[0] in parts else ()) + END
        for key in keys:
            body = entries[key].strip()
            body = re.sub(r'\[([^\]]+)\]\((?!https?://)([^)]+)\)', r'\1 (`\2`)', body)
            if key.endswith('.csv'):
                body = '```csv\n' + body + '\n```'
            sections.append('## Source · ' + key + '\n\n' + body)
        result[name] = ('\n\n---\n\n'.join(sections) + '\n').encode()
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    for name, data in attachments().items():
        target = ROOT / name
        if target.resolve() != target or target.is_symlink():
            parser.error(f'Unexpected output path for {name}')
        if args.check:
            if not target.is_file() or target.read_bytes() != data:
                parser.error(f'Rebuild {name}')
        else:
            target.parent.mkdir(exist_ok=True)
            target.write_bytes(data)
        print(hashlib.sha256(data).hexdigest(), name)
