"""Retrieve the referenced issuer editions and optionally re-create the audit page extract."""
import argparse
import hashlib
import json
import shutil
import tempfile
import urllib.request
import zipfile
from contextlib import closing
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REGISTER = ROOT / 'release' / 'source-register.json'


def digest(path):
    with path.open('rb') as stream:
        result = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            result.update(chunk)
    return result.hexdigest()


def verify(path, row):
    if digest(path) != row['sha256']:
        raise ValueError(f'{row["file"]}: digest differs from the reviewed source')
    if 'bytes' in row and path.stat().st_size != row['bytes']:
        raise ValueError(f'{row["file"]}: length differs from review')
    if row['kind'] == 'historical companion':
        with zipfile.ZipFile(path) as archive:
            if len(archive.namelist()) != row['members'] or archive.testzip():
                raise ValueError('Historical companion failed ZIP verification')


def recover(row, destination):
    path = destination / row['file']
    if path.exists():
        verify(path, row)
        return path
    request = urllib.request.Request(row['url'], headers={'User-Agent':'PublicRecordsVerification/1.0'})
    with tempfile.TemporaryDirectory(dir=destination) as work:
        temp = Path(work) / 'retrieved'
        with closing(urllib.request.urlopen(request, timeout=45)) as response, temp.open('wb') as out:
            shutil.copyfileobj(response, out)
        verify(temp, row)
        # All candidates for one name must have this exact digest.
        temp.replace(path)
    return path


def extract(packet, destination):
    from pypdf import PdfReader, PdfWriter
    out = destination / 'Independent_Audit_FY2025_pages41-67_new_extract.pdf'
    reader = PdfReader(packet)
    if len(reader.pages) != 67:
        raise ValueError('June packet does not contain its documented 67 pages')
    with tempfile.TemporaryDirectory(dir=destination) as work:
        temp = Path(work) / 'extract'
        writer = PdfWriter()
        for page in reader.pages[40:67]:
            writer.add_page(page)
        writer.write(temp)
        if len(PdfReader(temp).pages) != 27:
            raise ValueError('Incomplete local extract')
        if out.exists() and digest(out) != digest(temp):
            raise ValueError('Existing local extract has different bytes. Use a fresh output folder.')
        temp.replace(out)
    print(f'27-page local derivative {digest(out)}  {out.name}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dest', type=Path, required=True)
    parser.add_argument('--extract-audit', action='store_true', help='requires pypdf')
    args = parser.parse_args()
    args.dest.mkdir(parents=True, exist_ok=True)
    for source in json.loads(REGISTER.read_text(encoding='utf-8'))['verified_sources']:
        saved = recover(source, args.dest)
        print(f'{source["sha256"]}  {saved.name}')
    if args.extract_audit:
        extract(args.dest / 'City_June22_2026_Packet.pdf', args.dest)
