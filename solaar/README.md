# MX Master 3S on GNOME/X11

On Ubuntu 24.04 install `solaar python3-xlib tmux` with apt, reconnect the
mouse, and quit Solaar from the tray. From the repository root:

```sh
mkdir -p ~/.config/solaar
cp -i solaar/{rules.yaml,tmux-wheel.py} ~/.config/solaar/
solaar config 'MX Master 3S' thumb-scroll-mode on
solaar --window=hide
```

Merge instead of overwriting any existing rules. Adjust the two helper paths
in `rules.yaml` if your home differs. Ubuntu's Solaar package includes hidden
login autostart. Leave device-specific `config.yaml` local.

- Firefox: Ctrl+PageUp/PageDown (threshold 12).
- GNOME Terminal: previous/next local tmux session (threshold 18, 250 ms
  cooldown). Use the `set-titles` and `set-titles-string` settings from
  [the tmux config](../.tmux.conf). The `[#{b:client_tty}]` suffix on the
  window name distinguishes terminals attached to the same session.
  No action if the title doesn't identify exactly one client.
- Other applications: simulated horizontal scrolling (threshold 2).

Raise thresholds to reduce sensitivity. Restart Solaar after editing rules.
To restore native scrolling, disable Thumb Wheel Diversion in Solaar.
