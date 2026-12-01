#!/usr/bin/env python3
"""Compare two pinned upstream archives without extracting or executing them."""
import argparse
import hashlib
import json
from pathlib import Path
import tarfile

from rebuild import RESOURCE_DIRS, RESOURCE_SHA, RESOURCE_SHA256, preflight

REVIEW_SHA = '3c2cf025398bf4370ecad0f0ade11c5e1a62de36'
REVIEW_DIGEST = 'cd3c3c3318a739e7b2643cd68c6d4f82d7978c765e97d7c9263a4cbf25b2fd4b'


def inventory(path, commit, digest):
    with path.open('rb') as data:
        if hashlib.file_digest(data, 'sha256').hexdigest() != digest:
            raise ValueError(f'archive hash mismatch: {path}')
        data.seek(0)
        with tarfile.open(fileobj=data, mode='r:gz') as archive:
            root = f'Auto-claude-code-research-in-sleep-{commit}'
            preflight(archive, root)
            return {m.name[len(root) + 1:]: hashlib.file_digest(archive.extractfile(m), 'sha256').hexdigest()
                    for m in archive.getmembers() if m.isfile()}


def changes(old, new):
    return {'added': sorted(new.keys() - old), 'removed': sorted(old.keys() - new),
            'modified': sorted(p for p in old.keys() & new if old[p] != new[p])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline', type=Path)
    parser.add_argument('review', type=Path)
    args = parser.parse_args()
    old = inventory(args.baseline, RESOURCE_SHA, RESOURCE_SHA256)
    new = inventory(args.review, REVIEW_SHA, REVIEW_DIGEST)
    delta = changes(old, new)
    dirs = {d: {k: sum(p.startswith(d + '/') for p in paths) for k, paths in delta.items()} for d in RESOURCE_DIRS}
    native = lambda d: sorted(p.split('/')[1] for p in d if p.startswith('skills/') and p.endswith('/SKILL.md') and p.count('/') == 2)
    print(json.dumps({'baseline': RESOURCE_SHA, 'review_only': REVIEW_SHA, 'resource_dirs': dirs,
                      'native_counts': [len(native(d)) for d in (old, new)],
                      'new_skills': sorted(set(native(new)) - set(native(old))), 'all_files': delta}, indent=2))


if __name__ == '__main__':
    main()
