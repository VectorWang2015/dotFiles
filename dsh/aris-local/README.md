# ARIS / DSH 0.2.2-rc.5 — isolated candidate

`0.1.1-local.5` ports the prior local Research integration without deploying it. This directory holds the rebuild code, local source overrides and tests; do not add upstream archives, generated packages, profiles or credentials. The shipped package has no installers, lifecycle hooks or selected-model/default-preset override.

## Inputs checked 2026-12-01

| Input | Choice |
|---|---|
| [npm registry](https://registry.npmjs.org/dsh-aris) | `latest=0.1.1`, SHA-512 SRI pinned in [rebuild.py](rebuild.py). `dsh` runtime files come from this archive except for the listed local overrides. |
| [Official DSH 0.2.2-rc.5](https://github.com/deepseek-ai/deepseek-harness/tree/9c2670d3bce5275e0d1610272958121af87787bb) | Official tag `dsh-v0.2.2-rc.5` points to `9c2670d3bce5275e0d1610272958121af87787bb`. Tests used the **local** built checkout at `50f443a62a77cb829ea7f0005787e19c77eb17d3`, not an unmodified official build. Exact CLI, filesystem skill provider and MCP client peers; Node ≥24.9. |
| [Accepted resources](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/tree/2132036060e03e8d0df69a4b21e5971819c0c2d6) | Keep the local.4 resource baseline and npm-compatible Python bridge; 83 top-level skills. Archive SHA-256 `9db2b3f49bb7c2ade2700b0c205f5f6e4e13fa4547e2f6c0f867f00ad2818b55`. |
| [Latest main assessed, **not included**](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/tree/3c2cf025398bf4370ecad0f0ade11c5e1a62de36) | Nov 29; 143 commits ahead. Codeload SHA-256 `cd3c3c3318a739e7b2643cd68c6d4f82d7978c765e97d7c9263a4cbf25b2fd4b`. |

**Why hold the resource upgrade:** full trees 715→775 files (+60, 197 modified, none removed); within `skills`, `tools`, `templates`, `mcp-servers` +36/165 modified. 83→87 native skills (`citation-crosscheck`, `firecrawl-search`, `keenable-search`, `lean-formalize`). The Codex executable bridge changed, four alternative MCP server directories appeared, and three native skills reference `aris-fanout-leaf`, an upstream role outside the approved resource trees. A catalog count change alone cannot validate worker grants, transports, environment/credential handling or reviewer continuity. No upstream installers, agents, MCP config or model defaults were imported. See the [upstream comparison](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/compare/2132036060e03e8d0df69a4b21e5971819c0c2d6...3c2cf025398bf4370ecad0f0ade11c5e1a62de36).

## Rebuild and verify (no live profile)

Use a new private work directory and a built checkout; direct all scratch writes there, clear the inherited environment. Python ≥3.12 for extraction; an existing pytest environment is needed only for helper tests. Commands run from this directory. `rebuild.py` without archive arguments fetches the two **accepted** inputs, never moving `main`.

```sh
set -eu; umask 077
: "${WORK:?set an absolute private work directory}" "${DSH_CHECKOUT:?set the built RC.5 checkout}"
mkdir -p "$WORK/home"
TMPDIR="$WORK/home" python3 -B test_rebuild.py
python3 -B rebuild.py --archive "$WORK/npm.tgz" --resource-archive "$WORK/2132036060e03e8d0df69a4b21e5971819c0c2d6.tgz" --out "$WORK/new"
# Optional, read-only: compare both pinned upstream codeload archives.
python3 -B audit_resources.py "$WORK/2132036060e03e8d0df69a4b21e5971819c0c2d6.tgz" "$WORK/3c2cf025398bf4370ecad0f0ade11c5e1a62de36.tgz" > "$WORK/resource-delta.json"
cd "$WORK/new/package"
env -i HOME="$WORK/home" TMPDIR="$WORK/home" PATH="$PATH" DSH_CHECKOUT="$DSH_CHECKOUT" node --test tests/*.test.mjs
env -i HOME="$WORK/home" TMPDIR="$WORK/home" PATH="$PATH" "${PYTEST_PYTHON:-python3}" -I -B tests/helpers-offline.py
env -i HOME="$WORK/home" TMPDIR="$WORK/home" PATH="$PATH" npm_config_cache="$WORK/home/npm-cache" npm pack --ignore-scripts --offline --pack-destination "$WORK/new"
```

The builder rejects reused destinations, digest mismatches, links, traversal and unexpected catalog changes. The standalone Standard patch is a comparison/reference artifact, not part of the package bundle; **do not apply it over an operator's current Standard**. Reconcile local policy privately when testing a real assembly. Keep one runtime, no global skill provider, and only one opt-in Research preset. See [the candidate changes](overlay/LOCAL-CHANGES.md) for what still needs acceptance.
