"""Verify the reviewed reader edition and build a deterministic archive from that inventory."""
import argparse
import hashlib
import json
import re
import tempfile
import zipfile
from pathlib import Path
from urllib.parse import unquote, urlsplit

from reconcile import run

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = 'release/CONTENTS.sha256'
EDITION = 'Bc_Investigation_2026-12-04_v2'
DIRECTORIES = ('archive', 'data', 'docs', 'portfolio', 'scripts', 'sources', 'tests', 'release', '.github')
ROOT_FILES = ('README.md', 'MIGRATION.md', '.gitattributes', '.gitignore')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def members(root):
    paths = set(ROOT_FILES)
    for folder in DIRECTORIES:
        for f in (root / folder).rglob('*'):
            if f.is_file() and '__pycache__' not in f.parts and f.suffix != '.pyc':
                paths.add(f.relative_to(root).as_posix())
    return sorted(paths - {MANIFEST})


def verify(root):
    lines = (root/MANIFEST).read_text(encoding='utf-8').splitlines()
    expected = {}
    for line in lines:
        digest, name = line.split('  ', 1)
        if not re.fullmatch('[a-f0-9]{64}', digest) or name in expected:
            raise ValueError(f'Invalid or duplicate manifest entry: {name}')
        expected[name] = digest
    actual = members(root)
    if set(actual) != set(expected):
        raise ValueError(f'Inventory differs: {sorted(set(actual) ^ set(expected))}')
    for name, digest in expected.items():
        path = root / name
        content = path.read_bytes()
        if not content or sha(content) != digest:
            raise ValueError(f'Missing, empty or changed edition file: {name}')
        if path.suffix == '.pdf' and not content.startswith(b'%PDF-'):
            raise ValueError(f'Unreadable PDF header: {name}')
        if path.suffix != '.md':
            continue
        for target in re.findall(r'\]\(([^()\n]+)\)', content.decode('utf-8')):
            parsed = urlsplit(target)
            if parsed.path and not parsed.scheme and not (path.parent/unquote(parsed.path)).exists():
                raise ValueError(f'Unresolved local reference in {name}: {target}')
    checked = json.loads((root/'data/reconciliation_results.json').read_text(encoding='utf-8'))
    if run(root/'data') != checked:
        raise ValueError('Distributed statement receipt does not reproduce')
    return sorted(actual + [MANIFEST])


def build(root, out):
    files = verify(root)
    out.mkdir(parents=True, exist_ok=True)
    name = EDITION + '.zip'
    with tempfile.TemporaryDirectory(dir=out) as work:
        tmp = Path(work)/name
        with zipfile.ZipFile(tmp, 'w') as z:
            for item in files:
                entry = zipfile.ZipInfo(item, date_time=(2026,12,4,0,0,0))
                entry.compress_type = zipfile.ZIP_DEFLATED
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                z.writestr(entry, (root/item).read_bytes(), compresslevel=9)
        with zipfile.ZipFile(tmp) as z:
            if z.testzip() or z.namelist() != files:
                raise ValueError('Archive failed output verification')
            checkout = Path(work)/'reader'
            z.extractall(checkout)
            verify(checkout)
        checksum = sha(tmp.read_bytes())
        tmp.replace(out/name)
    (out/'SHA256SUMS.txt').write_text(f'{checksum}  {name}\n', encoding='utf-8', newline='\n')
    print(f'{len(files)} verified members; {name} SHA-256 {checksum}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--out', type=Path)
    group.add_argument('--verify-only', action='store_true')
    args = parser.parse_args()
    if args.verify_only:
        print(f'{len(verify(ROOT))} verified edition members')
    else:
        build(ROOT, args.out)
