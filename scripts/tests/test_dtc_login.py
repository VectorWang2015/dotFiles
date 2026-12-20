"""Test the launch handoff with a fake host and CLI, without reading real credentials."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

DTC = Path(__file__).resolve().parents[1] / 'dtc'


class LoginTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.env = dict(HOME=tmp.name, XDG_RUNTIME_DIR=tmp.name, PATH='/usr/bin:/bin')
        node = self.home / '.nvm/versions/node/v24.23.0/bin/node'
        node.parent.mkdir(parents=True)
        node.write_text('#!/bin/bash\n[[ ${DSH_TUI_TOKEN:-} == ${EXPECTED-fixture} ]]\n')
        node.chmod(0o700)
        self.login = self.home / 'dsh-termcode/3080.token'
        self.run_dtc('--prepare-web')

    def run_dtc(self, *args, data='', **env):
        return subprocess.run([DTC, *args], env={**self.env, **env}, input=data,
                              capture_output=True, text=True, timeout=4, check=True)

    def test_wait_then_share_login_until_next_start(self):
        client = subprocess.Popen([DTC, '--cwd', self.home], env={**self.env, 'DTC_WAIT_FOR_WEB': '1'},
                                  stderr=subprocess.DEVNULL)
        try:
            self.run_dtc('--web-output', data='ready\ndsh web: http://127.0.0.1:3080/?token=fixture\n')
            self.assertEqual(client.wait(timeout=4), 0)
        finally:
            if client.poll() is None:
                client.terminate()
                client.wait()
        self.assertEqual(self.login.stat().st_mode & 0o777, 0o600)
        self.run_dtc('ls')
        self.run_dtc('send', 'id', 'text')
        self.run_dtc('--prepare-web')
        self.assertEqual(self.login.stat().st_size, 0)

    def test_only_the_first_local_entry_and_no_override(self):
        lines = ('dsh web: http://127.0.0.1:4000/?token=other\n'
                 'dsh web: http://example.org:3080/?token=other\n'
                 'dsh web: http://127.0.0.1:3080/?token=fixture\n'
                 'dsh web: http://127.0.0.1:3080/?token=later\n')
        self.run_dtc('--web-output', data=lines)
        self.run_dtc()
        self.run_dtc('ls', '--attach', '4000', EXPECTED='')
        self.run_dtc('ls', '--token-stdin', EXPECTED='')
        self.run_dtc('ls', DSH_TUI_TOKEN='explicit', EXPECTED='explicit')
        self.login.chmod(0o644)
        self.run_dtc('ls', EXPECTED='')


if __name__ == '__main__':
    unittest.main()
