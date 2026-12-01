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

## Install and check

In the deployment copy of `profiles/web`, run `pnpm install --frozen-lockfile`. Keep the Linxin workspace overrides: aggregate, Session ID and transitive Linxin packages are pinned to 0.4.21 for RC.5. The standalone Pet is mounted; the aggregate Pet and Liangshen are disabled. DeepEye and Ads are dependencies only. The retired updater, ARIS/Research, BTW and custom Agent Desktop are not mounted.

Use the target checkout’s DSH CLI with `DSH_HOME` set to the staging directory and `--profile web --dump-config`; verify there are no unmatched override warnings before promotion. The public patch carries tool/permission policy, not provider definitions, model-specific compaction, accounts, machine UI preferences or endpoints. Apply those only in a separately held local overlay. Do not publish composed output. Keep the previous launcher, core, profile and plugin directories available as one rollback set.
