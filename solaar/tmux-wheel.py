"""Navigate windows or sessions from the focused GNOME Terminal."""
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
    fmt = '#{client_tty}\t#{session_id}\t#{session_windows}\t#S:#I:#W [#{b:client_tty}] - "'
    result = subprocess.run(['/usr/bin/tmux', 'list-clients', '-F', fmt],
                            capture_output=True, text=True, timeout=1)
    matches = []
    for line in result.stdout.splitlines():
        fields = line.split('\t', 3)
        if len(fields) == 4 and fields[3] and title.startswith(fields[3]):
            matches.append((fields[0], fields[1], int(fields[2])))
    return matches[0] if len(matches) == 1 else None


if __name__ == '__main__':
    mode, direction = sys.argv[1:]
    d = Display()
    xid = active(d)
    with (Path(os.environ['XDG_RUNTIME_DIR']) / 'solaar-tmux-wheel').open('a+') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        lock.seek(0)
        if mode == 'window' and time.monotonic() - float(lock.read() or 0) < 0.15:
            sys.exit(0)
        target = client(d, xid)
        if not target or active(d) != xid:
            sys.exit(0)
        tty, session, windows = target
        if mode == 'session':
            args = ['switch-client', '-c', tty, {'prev': '-p', 'next': '-n'}[direction]]
        elif mode == 'window':
            if windows < 2:
                sys.exit(0)
            args = [{'prev': 'previous-window', 'next': 'next-window'}[direction], '-t', session]
        else:
            sys.exit(2)
        subprocess.run(['/usr/bin/tmux', *args], check=True, timeout=1)
        if mode == 'window':
            lock.truncate(0)
            lock.write(str(time.monotonic()))
