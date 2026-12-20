"""Test the workspace launcher without starting terminals, servers, or user tools."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'start_workspace_on_boot.sh'


class LauncherTests(unittest.TestCase):
    def run_launcher(self, occupied=False, existing=True, repo=True, nonce=None, toolchain=True,
                     full=False, dtc_session=""):
        with tempfile.TemporaryDirectory(prefix='dsh-launcher-test-') as tmp:
            root = Path(tmp)
            home = root / 'home'
            bin_dir = root / 'bin'
            local_bin = home / '.local/bin'
            local_bin.mkdir(parents=True)
            (local_bin / 'dtc').symlink_to('/bin/true')
            bin_dir.mkdir()
            if repo:
                (home / 'Workspace/deepseek-harness-0.3.0-rc.4').mkdir(parents=True)
            if toolchain:
                node_bin = home / '.nvm/versions/node/v24.23.0/bin'
                node_bin.mkdir(parents=True)
                for name in ('node', 'corepack'):
                    (node_bin / name).symlink_to('/bin/true')
            log = root / 'calls'
            (bin_dir / 'ss').write_text('#!/bin/bash\nif [[ "$OCCUPIED" == 1 ]]; then echo LISTEN; fi\nexit 0\n')
            (bin_dir / 'tmux').write_text('''#!/bin/bash
printf '%s\\n' "$*" >> "$CALL_LOG"
case "$1" in
list-sessions) if [[ -n "$DTC_SESSION" ]]; then echo '$7' "$DTC_SESSION"; fi; if [[ "$EXISTING" == 1 ]]; then echo '$1 1-workspace'; fi ;;
new-session) echo '$2' ;;
new-window) echo '@2' ;;
esac
exit 0
''')
            for path in bin_dir.iterdir():
                path.chmod(0o700)
            env = {**os.environ, 'HOME': str(home), 'PATH': str(bin_dir) + os.pathsep + os.environ['PATH'],
                   'DTC_SESSION': dtc_session, 'OCCUPIED': str(int(occupied)), 'EXISTING': str(int(existing)), 'CALL_LOG': str(log)}
            env.pop('DSH_UPGRADE_TRANSACTION', None)
            if nonce is not None:
                env['DSH_UPGRADE_TRANSACTION'] = nonce
            args = ['-p', str(home)] if full else ['--dsh-only']
            result = subprocess.run(['/bin/bash', str(SCRIPT), *args], env=env, capture_output=True, text=True, timeout=5)
            calls = log.read_text() if log.exists() else ''
            return result, calls

    def test_dsh_only_uses_selected_checkout_without_labor_or_attach(self):
        result, calls = self.run_launcher()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('deepseek-harness-0.3.0-rc.4', calls)
        self.assertIn('/v24.23.0/bin:"$PATH"', calls)
        self.assertIn('/v24.23.0/bin/corepack pnpm@11.28.5 dsh web --port 3080', calls)
        for forbidden in ['task next', 'attach', 'run-shell', 'WARN']:
            self.assertNotIn(forbidden, calls)

    def test_full_launch_starts_one_detached_client_even_if_host_exists(self):
        for occupied in (False, True):
            result, calls = self.run_launcher(full=True, occupied=occupied)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(calls.count('-s dsh -n dtc'), 1)
            self.assertIn('/.local/bin/dtc --cwd ', calls)
            self.assertIn('attach -t $2', calls)
            self.assertEqual('--web-output' in calls, not occupied)
            self.assertEqual('DTC_WAIT_FOR_WEB=1' in calls, not occupied)

    def test_existing_dsh_session_is_left_alone(self):
        for name in ('dsh', '4-dsh'):
            result, calls = self.run_launcher(full=True, occupied=True, dtc_session=name)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertNotIn('/.local/bin/dtc', calls)
            self.assertIn('attach -t $7', calls)

    def test_transaction_nonce_is_explicitly_forwarded_to_new_server(self):
        result, calls = self.run_launcher(nonce='unique-test-transaction')
        self.assertEqual(result.returncode, 0)
        self.assertIn('DSH_UPGRADE_TRANSACTION=unique-test-transaction ', calls)
        self.assertIn('/bin/corepack pnpm@11.28.5 dsh web --port 3080', calls)

    def test_missing_node_toolchain_does_not_open_window(self):
        result, calls = self.run_launcher(toolchain=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn('new-window', calls)

    def test_occupied_port_never_starts_another_instance(self):
        result, calls = self.run_launcher(occupied=True)
        self.assertEqual(result.returncode, 0)
        self.assertNotIn('new-window', calls)
        self.assertNotIn('send-keys', calls)

    def test_missing_workspace_creates_container_but_no_unrelated_tasks(self):
        result, calls = self.run_launcher(existing=False)
        self.assertEqual(result.returncode, 0)
        self.assertIn('new-session', calls)
        self.assertIn('new-window', calls)
        self.assertNotIn('task next', calls)
        self.assertNotIn('attach', calls)

    def test_missing_checkout_fails_before_server_start(self):
        result, calls = self.run_launcher(repo=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn('new-window', calls)


if __name__ == '__main__':
    unittest.main()
