#!/usr/bin/env bash
# Linux. Materialize the profile's link: target in a fresh staging DSH home.
set -euo pipefail
if (( $# != 3 )); then
  echo "Usage: bash $0 STAGING_DSH_HOME BUILT_RC5_CORE dsh-pet-0.4.9.tgz" >&2
  exit 2
fi
here=$(dirname "$(realpath "$0")")
home=$(realpath "$1"); core=$(realpath "$2"); archive=$(realpath "$3")
pet="$home/plugins/dsh-pet-0.4.9"
sha=cad71a7a93823cfa2507670fd3dcc9dc80460ad0e85645207e1c8a5f1c37aba8a0c3ca0c158c3c20aa94f8fa8a41e8024634dbd18aedf32bf5f44abbc82e7d14
[[ -d $home && -f $archive ]]
printf '%s  %s\n' "$sha" "$archive" | sha512sum -c -
node -e 'if (require(process.argv[1]).version !== "0.2.2-rc.5") process.exit(1)' "$core/package.json"
mkdir -p "$home/plugins"
mkdir "$pet"  # Never merge into a previous installation.
tar -xzf "$archive" --strip-components=1 -C "$pet"
cp -R "$here/pet-runtime-deps" "$pet/runtime-deps"
(cd "$pet/runtime-deps" && pnpm install --frozen-lockfile --prod --ignore-scripts)
python3 - "$pet" "$core" <<'PY'
import json, os, sys
from pathlib import Path
pet, core = map(Path, sys.argv[1:]); manifest = json.loads((pet / 'package.json').read_text())
peers = {}
for pattern in ('packages/*/*/package.json', 'vendor/*/package.json'):
    for path in core.glob(pattern):
        peers[json.loads(path.read_text())['name']] = path.parent
for name in ('react', 'react-dom'):
    peers[name] = (core / 'apps/web/node_modules' / name).resolve(strict=True)
for section, names in [('dependencies', manifest['dependencies']), ('peerDependencies', manifest['peerDependencies'])]:
    for name in names:
        target = (pet / 'runtime-deps/node_modules' / name if section == 'dependencies' else peers[name]).resolve(strict=True)
        link = pet / 'node_modules' / name
        link.parent.mkdir(parents=True, exist_ok=True)
        link.symlink_to(os.path.relpath(target, link.parent) if section == 'dependencies' else target)
PY
(cd "$pet" && node --input-type=module -e "await import('dsh-pet')")
