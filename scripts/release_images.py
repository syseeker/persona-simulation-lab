"""Build commit-linked OCI images; publish only from a verified, clean checkout."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--revision', required=True)
    parser.add_argument('--registry', required=True)
    parser.add_argument('--base-path', default='')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if not re.fullmatch('[0-9a-f]{40,64}', args.revision):
        parser.error('Supply the full verified commit')
    if subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip() != args.revision:
        parser.error('The checkout does not match the release commit')
    if subprocess.check_output(['git', 'status', '--porcelain', '--untracked-files=no'], text=True).strip():
        parser.error('Commit and verify tracked changes before publishing images')
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._:/-]+', args.registry):
        parser.error('Use a registry image path without credentials')
    args.output.mkdir(parents=True, exist_ok=True)
    images = []
    for name, base in [('web-local', ''), ('web-hosted', args.base_path), ('backend', ''), ('worker', '')]:
        kind = name if name in {'backend', 'worker'} else 'web'
        metadata = args.output / (name + '.metadata.json')
        image = args.registry.rstrip('/') + '/' + name + ':' + args.revision
        subprocess.run(['docker', 'buildx', 'build', '--push', '--file', f'deploy/Dockerfile.{kind}',
                        '--tag', image, '--build-arg', 'SOURCE_REVISION=' + args.revision,
                        '--build-arg', 'LAB_BASE_PATH=' + base, '--metadata-file', str(metadata), '.'], check=True)
        digest = json.loads(metadata.read_text())['containerimage.digest']
        if not re.fullmatch('sha256:[0-9a-f]{64}', digest):
            raise ValueError('The image builder did not return an immutable digest')
        images.append({'role': name, 'tag': image, 'image': image.rsplit(':', 1)[0] + '@' + digest,
                       'digest': digest, 'base_path': base})
    manifest = args.output / 'release-manifest.json'
    manifest.write_text(json.dumps({'source_revision': args.revision, 'images': images}, indent=2) + '\n')
    (args.output / 'SHA256SUMS').write_text(hashlib.sha256(manifest.read_bytes()).hexdigest() + '  release-manifest.json\n')


if __name__ == '__main__':
    main()
