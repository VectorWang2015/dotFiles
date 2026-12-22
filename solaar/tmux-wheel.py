"""Switch only the tmux client identified by the focused GNOME Terminal title."""
import fcntl
import os
import subprocess
import sys
import time
from pathlib import Path
from Xlib.display import Display


def active(d):
    return int(d.screen().root.get_full_property(d.intern_atom('_NET_ACTIVE_WINDOW'), 0).value[0])


def client(d, xid):
    w = d.create_resource_object('window', xid)
    if 'Gnome-terminal' not in (w.get_wm_class() or ()):
        return None
    title = w.get_full_property(d.intern_atom('_NET_WM_NAME'), 0).value.decode('utf8', 'replace')
    # Include the terminal number: two clients can share a session and window.
    result = subprocess.run(['/usr/bin/tmux', 'list-clients', '-F', '#{client_tty}\t#S:#I:#W [#{b:client_tty}] - "'],
                            capture_output=True, text=True, timeout=1)
    matches = [tty for line in result.stdout.splitlines() for tty, sep, prefix in [line.partition('\t')]
               if sep and prefix and title.startswith(prefix)]
    return matches[0] if len(matches) == 1 else None


if __name__ == '__main__':
    direction = {'prev': '-p', 'next': '-n'}[sys.argv[1]]
    d = Display()
    xid = active(d)
    with (Path(os.environ['XDG_RUNTIME_DIR']) / 'solaar-tmux-wheel').open('a+') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        lock.seek(0)
        if time.monotonic() - float(lock.read() or 0) < 0.25:
            sys.exit(0)
        tty = client(d, xid)
        if tty and active(d) == xid:
            subprocess.run(['/usr/bin/tmux', 'switch-client', '-c', tty, direction], check=True, timeout=1)
            lock.truncate(0)
            lock.write(str(time.monotonic()))
