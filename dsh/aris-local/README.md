# ARIS / DSH 0.3.0-rc.4 — isolated candidate

`0.1.1-local.6` ports the prior local Research integration without deploying it. This directory holds the rebuild code, local source overrides and tests; do not add upstream archives, generated packages, profiles or credentials. The shipped package has no installers, lifecycle hooks or selected-model/default-preset override.

## Inputs checked 2026-12-20

| Input | Choice |
|---|---|
| [npm registry](https://registry.npmjs.org/dsh-aris) | `latest=0.1.1`, SHA-512 SRI pinned in [rebuild.py](rebuild.py). `dsh` runtime files come from this archive except for the listed local overrides. |
| [Official DSH 0.3.0-rc.4](https://github.com/deepseek-ai/deepseek-harness/tree/22a53e17f6b4c38096bfa655da76c46f2f9887b3) | Official tag `dsh-v0.3.0-rc.4` points to `22a53e17f6b4c38096bfa655da76c46f2f9887b3`. The local checkout HEAD matches this tag. Exact CLI, filesystem skill provider and MCP client peers; Node `^24.22.3 || >=26.13.1`. |
| [Accepted resources](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/tree/2132036060e03e8d0df69a4b21e5971819c0c2d6) | Keep the local.5 resource baseline and npm-compatible Python bridge; 83 top-level skills. Archive SHA-256 `9db2b3f49bb7c2ade2700b0c205f5f6e4e13fa4547e2f6c0f867f00ad2818b55`. |
| [Latest main assessed, **not included**](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/tree/cc50a8d9471dc39dbda1c6487ffcb65deeda3e96) | Dec 15; inventory only. Codeload SHA-256 `a208115aa66aff74833e380001e347bc49969dda37d785d4c77df53171ebaeaa`. |

**Why hold the resource upgrade:** among `skills`, `tools`, `templates`, `mcp-servers` 41 files added and 171 modified; 83→88 native skills (`citation-crosscheck`, `firecrawl-search`, `keenable-search`, `lean-formalize`, `webrouter-search`). New transports and the `aris-fanout-leaf` role need separate review. A catalog count change alone cannot validate worker grants, transports, environment/credential handling or reviewer continuity. No upstream installers, agents, MCP config or model defaults were imported. See the [upstream comparison](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/compare/2132036060e03e8d0df69a4b21e5971819c0c2d6...cc50a8d9471dc39dbda1c6487ffcb65deeda3e96).

## Rebuild and verify (no live profile)

Use a new private work directory and a built checkout; direct all scratch writes there, clear the inherited environment. Python ≥3.12 for extraction; an existing pytest environment is needed only for helper tests. Commands run from this directory. `rebuild.py` without archive arguments fetches the two **accepted** inputs, never moving `main`.

```sh
set -eu; umask 077
: "${WORK:?set an absolute private work directory}" "${DSH_CHECKOUT:?set the built RC.4 checkout}"
mkdir -p "$WORK/home"
TMPDIR="$WORK/home" python3 -B test_rebuild.py
python3 -B rebuild.py --archive "$WORK/npm.tgz" --resource-archive "$WORK/2132036060e03e8d0df69a4b21e5971819c0c2d6.tgz" --out "$WORK/new"
# Optional, read-only: compare both pinned upstream codeload archives.
python3 -B audit_resources.py "$WORK/2132036060e03e8d0df69a4b21e5971819c0c2d6.tgz" "$WORK/cc50a8d9471dc39dbda1c6487ffcb65deeda3e96.tgz" > "$WORK/resource-delta.json"
cd "$WORK/new/package"
env -i HOME="$WORK/home" TMPDIR="$WORK/home" PATH="$PATH" DSH_CHECKOUT="$DSH_CHECKOUT" node --test tests/*.test.mjs
env -i HOME="$WORK/home" TMPDIR="$WORK/home" PATH="$PATH" "${PYTEST_PYTHON:-python3}" -I -B tests/helpers-offline.py
env -i HOME="$WORK/home" TMPDIR="$WORK/home" PATH="$PATH" npm_config_cache="$WORK/home/npm-cache" npm pack --ignore-scripts --offline --pack-destination "$WORK/new"
```

The builder rejects reused destinations, digest mismatches, links, traversal and unexpected catalog changes. The standalone Standard patch is a comparison/reference artifact, not part of the package bundle; **do not apply it over an operator's current Standard**. Reconcile local policy privately when testing a real assembly. Keep one runtime, no global skill provider, and only one opt-in Research preset. See [the candidate changes](overlay/LOCAL-CHANGES.md) for what still needs acceptance.
