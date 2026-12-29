"""Build the portable Treasures skill from an explicit list of public files."""
import argparse
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from build_suite import attachments, ROOT

SKILL = ROOT / 'skills/treasures'
COPY = SKILL / 'references/Treasures.md'
ARCHIVE = ROOT / 'treasures.zip'
SOURCES = ('SKILL.md', 'references/Weekly.md', 'scripts/feedback.py')


def safe(path):
    if path.resolve() != path or path.is_symlink():
        raise ValueError(f'Unexpected path: {path}')
    return path


def contents():
    data = {f'treasures/{key}': safe(SKILL / key).read_bytes() for key in SOURCES}
    data['treasures/references/Treasures.md'] = attachments()['Treasures.md']
    return data


def package(data):
    stream = BytesIO()
    with ZipFile(stream, 'w') as archive:
        for key, content in sorted(data.items()):
            info = ZipInfo(key)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, content, compress_type=ZIP_DEFLATED)
    return stream.getvalue()


def check():
    expected = contents()
    if safe(COPY).read_bytes() != expected['treasures/references/Treasures.md']:
        raise ValueError('Rebuild the bundled workflow')
    with ZipFile(safe(ARCHIVE)) as archive:
        if sorted(archive.namelist()) != sorted(expected) or archive.comment:
            raise ValueError('Unexpected archive entries')
        for info in archive.infolist():
            data = expected[info.filename]
            if (info.external_attr >> 16 != 0o100644 or info.extra or info.comment
                    or info.file_size != len(data) or archive.read(info) != data):
                raise ValueError(f'Rebuild {info.filename}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    if not parser.parse_args().check:
        data = contents()
        safe(COPY).write_bytes(data['treasures/references/Treasures.md'])
        safe(ARCHIVE).write_bytes(package(data))
    check()
    print('Treasures skill matches all four reviewed files.')
