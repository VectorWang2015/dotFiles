# MX Master 3S on GNOME/X11

On Ubuntu 24.04 install `solaar python3-xlib tmux` with apt, reconnect the
mouse, and quit Solaar from the tray. From the repository root:

```sh
mkdir -p ~/.config/solaar
cp -i solaar/{rules.yaml,tmux-wheel.py} ~/.config/solaar/
solaar config 'MX Master 3S' thumb-scroll-mode on
solaar config 'MX Master 3S' divert-keys 'Back Button' Diverted
solaar config 'MX Master 3S' divert-keys 'Forward Button' Diverted
solaar --window=hide
```

Merge instead of overwriting any existing rules. Adjust the two helper paths
in `rules.yaml` if your home differs. Ubuntu's Solaar package includes hidden
login autostart. Leave device-specific `config.yaml` local.

- Firefox: Back selects the next tab (Ctrl+PageDown), Forward the previous
  (Ctrl+PageUp). The wheel scrolls horizontally.
- GNOME Terminal: Back selects the next tmux session, Forward the previous.
  The wheel switches windows
  within the session (threshold 12, 150 ms cooldown). Nothing happens with only
  one window. Use the `set-titles` and `set-titles-string` settings from
  [the tmux config](../.tmux.conf). The `[#{b:client_tty}]` suffix on the
  window name distinguishes terminals attached to the same session.
  No action if the title doesn't identify exactly one client.
- Other applications: simulated Back/Forward clicks and horizontal scrolling (threshold 2).

Raise thresholds to reduce sensitivity. Restart Solaar after editing rules.
To restore native behavior, disable Thumb Wheel Diversion and reset both
Back and Forward to Regular in Solaar's Key/Button Diversion settings.
