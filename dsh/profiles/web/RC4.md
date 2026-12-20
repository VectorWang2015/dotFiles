# Web profile — DSH 0.3.0-rc.4

Use a built 0.3.0-rc.4 checkout and pnpm 11.28.5. Copy the profile files into `profiles/web` in a fresh staging DSH home. Keep the workspace overrides (Linxin 0.4.32). Do not copy an earlier installation's `node_modules`, composed configuration or session data.

## Inputs for the frozen lock

Place the following archives under the staging home, preserving the paths below. Use the exact builds matching the SHA-512 integrity entries in `pnpm-lock.yaml`; a matching version alone is not enough.

| Bundle | Required path |
| --- | --- |
| Agent Desktop 0.2.4 | `plugins/dsh-agent-desktop/releases/dsh-agent-desktop-0.2.4.tgz` |
| ARIS 0.1.1-local.6 | `plugins/dsh-aris/releases/dsh-aris-0.1.1-local.6.tgz` |
| workspace-open 1.3.0 | `plugins/dsh-workspace-open/releases/dsh-workspace-open-1.3.0.tgz` |
| Copilot Board 0.1.2 (supply separately; not distributed here) | `plugins/dsh-copilot-board/releases/dsh-copilot-board-0.1.2.tgz` |

Without Board, remove `dsh-copilot-board` from both `dependencies` and `dsh.profile.bundles` **in the staging copy only**. Run `pnpm install --lockfile-only --no-frozen-lockfile` there first. This produces a Board-free variant, not the original frozen installation.

**Pet is paused.** The lock retains the `plugins/dsh-pet-0.4.9` link, but the standalone bundle is not selected and `web-ui-pet` is disabled. Preserve any existing Pet directory separately; do not follow the older activation steps. Liangshen also remains disabled.

## Install and verify

1. In the staged `profiles/web`, run `pnpm install --frozen-lockfile`. Keep native Desktop runtime settings and model configuration in local overlays only.
2. Set `DSH_HOME` to the staging home and use the target CLI to run `dsh --profile web --dump-config`. Check for unmatched overrides and missing packages. Do not publish the output.
3. In a disposable Web instance, check that Standard and Research sessions start, that the two Pet clients are inactive and that the selected bundles mount. Standard follows the RC.4 Web preset, including built-in skills, Cordis and document tools, with subagent interruption disabled. The public policy keeps plugin management and market tools disabled. Ralph is no longer injected into Standard.

Keep the previous core, launcher, profile, plugins and pre-upgrade data backup together for rollback.
