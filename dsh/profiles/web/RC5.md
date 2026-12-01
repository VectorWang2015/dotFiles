# RC.5 Web profile — deployment from the public baseline

This profile targets **DSH 0.2.2-rc.5**, Node 24.23.0 and pnpm 11.28.5. Work in a fresh staging DSH home, not on top of a running installation. Copy this profile to `profiles/web` and keep `plugins` in the same home. Do not copy an old `node_modules`, private settings, credentials or session data into the repository.

## Prepare the local package inputs

1. Copy the tracked `dsh-workspace-open-1.2.0.tgz` to `plugins/dsh-workspace-open/releases/` in the staging home.
2. **Copilot Board 0.1.1 is private.** Its original source/archive has a deployment-specific service default and reads local account/usage data. Neither is distributed here. The exact candidate manifest and lock retain the relative tarball reference and its integrity. For an exact install, supply the matching, separately held archive at `plugins/dsh-copilot-board/releases/dsh-copilot-board-0.1.1.tgz`. Without it, remove `dsh-copilot-board` from **both** `dependencies` and `dsh.profile.bundles` in your deployment copy before running `pnpm install --lockfile-only --no-frozen-lockfile`; use the resulting local lock for installation. Do not commit that variant or substitute a dummy archive. Isolate OS `HOME` as well as `DSH_HOME` when testing a private board.
3. Prepare the separate **`dsh-pet@0.4.9`** link target on the deployment machine. With a built RC.5 checkout, the specified Node/pnpm on `PATH`, and `STAGING_DSH_HOME`, `RC5_CORE` and `PROFILE` set to absolute paths (the latter points at this profile), run from an empty download directory:

   ```sh
   npm pack --ignore-scripts dsh-pet@0.4.9
   bash "$PROFILE/prepare-pet.sh" "$STAGING_DSH_HOME" "$RC5_CORE" "$PWD/dsh-pet-0.4.9.tgz"
   ```

   The helper verifies the archive SHA-512 before extracting it into a **new** `plugins/dsh-pet-0.4.9` directory. Only its six production libraries are installed with the separate `pet-runtime-deps` frozen lock; no Electron binaries or development dependencies are required. The twelve DSH/Cordis and React peers resolve to the **same built checkout that runs Web**. A profile-wide registry install of Pet or peers can create duplicate service/React instances. If the checkout moves, prepare a fresh target against its new path. A failed preparation is not deployable; retry in a fresh staging home.

4. The post-repair profile selects both ARIS and Agent Desktop. Copy the tracked Desktop 0.2.3 archive into `plugins/dsh-agent-desktop/releases/`. Rebuild ARIS `0.1.1-local.5` per [the ARIS instructions](../../aris-local/README.md) and put the verified archive (`4941720d30c4bc399ac2b90839680f7841bc02441d16abb3cc9068b7aec928d2`, SHA-256) in `plugins/dsh-aris/releases/`. Do not replace Standard or restore an old profile patch. In a separate Web process both packages mounted together, Standard and Research sessions could be created, an ordinary pre-upgrade history was readable, and `skills/list` returned 0 of the 83 ARIS skills for Standard and all 83 for Research. This did not run a real reviewer or take control of a desktop.

## Install and check

In the deployment copy of `profiles/web`, run `pnpm install --frozen-lockfile`. Keep the Linxin workspace overrides: aggregate, Session ID and transitive Linxin packages are pinned to 0.4.21 for RC.5. The standalone Pet is mounted; the aggregate Pet and Liangshen are disabled. DeepEye and Ads are dependencies only. The retired updater and BTW are not mounted. ARIS was hot-enabled on the running RC.5 host: after browser reload, new Standard and Research sessions reported 0 and 83 ARIS skills respectively. A Research session from before the core upgrade returned historical events and the full 83-skill catalog. No reviewer inference was requested. To revert the activation, deselect only the `dsh-aris` bundle; keep the dependency and historical sessions.

Use the target checkout’s DSH CLI with `DSH_HOME` set to the staging directory and `--profile web --dump-config`; verify there are no unmatched override warnings before promotion. The public patch carries tool/permission policy, not provider definitions, model-specific compaction, accounts, machine UI preferences or endpoints. Apply those only in a separately held local overlay. Do not publish composed output. Keep the previous launcher, core, profile and plugin directories available as one rollback set.

## Optional Agent Desktop

The validated RC.5 release of the separate Agent Desktop plugin is `0.2.3` (source commit `e3a4976`, archive SHA-256 `c5d34b7d124f64763284ae8df3b0d762dc6f3c7d49700a50102bd45ba9fcc528`). The archived package under `dsh/plugins/dsh-agent-desktop/releases/` does not enable the plugin by itself. Retain the deployment-specific native `runtimeRoot` when enabling; do not copy private worker or display state. After hot-enabling on the RC.5 host, an authenticated test created a fresh Standard session, started its private native-X11 desktop, fetched and decoded the 640×480 PNG header, then stopped only that test desktop. Four additional isolated native tests exercised input, preview, window operations and cleanup. This does not claim that human takeover or every host application was tested on production. Deselect only the `dsh-agent-desktop` bundle to disable it, after users have saved and stopped any active private desktops.

## Session regression gate

A healthy Host plugin inventory does not establish that the Standard Agent can start. RC.5 removed `@deepseek-ai/dsh-tool-subagent-control/list-agents` and replaced `modelSelectionSettings` with `modelSelection` / `modelDiscovery`. Check every enabled preset (including future Research ports), not just root entries. Do not redeploy a pre-fix private staging profile unchanged.

After authenticating a disposable browser context against the candidate, import `checkSession` from `check-session.mjs` into your Playwright driver and run `await page.evaluate(checkSession, { historyId, cwd, blankId })`. Supply a nonempty **ordinary** session from before the upgrade (a child requires its durable parent address), an existing test directory and a dedicated fresh or previously blank test session ID. This can leave one empty session; it sends no prompt, calls no model and returns no conversation text. Require this gate **in addition to** the plugin inventory, model catalog and UI checks. For an additional preset pass `preset` and a separate `blankId`.
