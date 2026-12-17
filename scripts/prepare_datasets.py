"""Explicit, noninteractive source preparation and integrity check; never used at startup."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import pyarrow.parquet as pq

from learning_lab.ngc_personas import LICENSE_URL, file_sha256, verify_pinned_install
from learning_lab.personas import DATASET, REVISION
from learning_lab.settings import ROOT, data_root


def validate_hf() -> dict:
    base = data_root()
    paths = sorted((base / 'hf/data').glob('*.parquet'))
    report_path = base / 'persona-audit.json'
    result = {'source': 'hf-profile-only', 'dataset': DATASET, 'revision': REVISION,
              'license': 'CC BY 4.0', 'ready': False, 'shards': len(paths)}
    if not paths or not report_path.is_file():
        result['reason'] = 'Source shards or their local audit are missing'
        return result
    try:
        audit = json.loads(report_path.read_text())
        hashes = {path.name: file_sha256(path) for path in paths}
        rows = sum(pq.ParquetFile(path).metadata.num_rows for path in paths)
        valid = (audit.get('dataset') == DATASET and audit.get('revision') == REVISION
                 and audit.get('license') == 'CC BY 4.0' and audit.get('file_sha256') == hashes
                 and audit.get('row_count') == rows and audit.get('distinct_ids') == rows
                 and not audit.get('ocean_fields_present'))
        result.update(ready=valid, row_count=rows, file_sha256=hashes,
                      integrity='matching locally recorded audit' if valid else 'audit mismatch')
    except (OSError, ValueError, KeyError):
        result['reason'] = 'Source or local audit could not be verified'
    return result


def validate_ngc() -> dict:
    result = {'source': 'ngc', 'resource': 'Singapore Nemotron Personas Extended',
              'revision': '0.0.1', 'license_url': LICENSE_URL, 'ready': False}
    try:
        manifest = verify_pinned_install(ROOT)
        result.update(ready=True, sha256=manifest['sha256'], row_count=manifest['audit']['row_count'],
                      integrity='matching pinned local provenance and full behavioural audit')
    except (OSError, ValueError, KeyError, TypeError):
        result['reason'] = 'Pinned source and its provenance are absent or invalid'
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', choices=('hf', 'ngc', 'all'), default='all')
    parser.add_argument('--download', action='store_true', help='Explicitly fetch the pinned source before validation')
    args = parser.parse_args()
    if args.download and args.source == 'all':
        parser.error('Choose one source explicitly when downloading')
    if args.download and args.source == 'hf':
        subprocess.run([sys.executable, str(Path(__file__).with_name('inspect_personas.py')), '--download'],
                       check=True)
    elif args.download:
        from install_ngc_personas import install
        install()
    results = [validate_hf()] if args.source == 'hf' else [validate_ngc()] if args.source == 'ngc' else [validate_hf(), validate_ngc()]
    print(json.dumps({'datasets': results, 'ready': all(row['ready'] for row in results)}, indent=2))
    return 0 if all(row['ready'] for row in results) else 1


if __name__ == '__main__':
    raise SystemExit(main())
