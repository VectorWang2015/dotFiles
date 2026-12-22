# dotFiles
```
     _       _   _____ _ _           
  __| | ___ | |_|  ___(_) | ___  ___ 
 / _` |/ _ \| __| |_  | | |/ _ \/ __|
| (_| | (_) | |_|  _| | | |  __/\__ \
 \__,_|\___/ \__|_|   |_|_|\___||___/
                                     
```
## This is a backup for my i3wm configs and scripts
* .vimrc: vim config
* init.vim: neo vim config
* .tmux.conf: tmux config
* .zshrc: zsh config, from my workstation (see [.zshrc customizations](#zshrc-customizations))
* i3: i3wm configs and i3block configs
* rofi: rofi configs, including a custom theme
* scripts: including a lockscreen script and i3block scripts
* [solaar](solaar/): MX Master 3S thumb wheel for Firefox and tmux (GNOME/X11)
* tmux: tmux scripts
* vbacklight: a backlight controller for my laptop (should have used "light")
```
.
├── i3
│   ├── config
│   └── i3blocks.conf
├── init.vim
├── ranger
│   ├── commands.py
│   └── rc.conf
├── README.md
├── rofi
│   ├── config.rasi
│   └── custom.rasi
├── scripts
│   ├── i3scripts
│   │   ├── bandwidth
│   │   ├── bandwidth3
│   │   ├── battery
│   │   ├── cpu_usage
│   │   ├── disk
│   │   ├── iface
│   │   ├── keyindicator
│   │   ├── load_average
│   │   ├── mediaplayer
│   │   ├── memory
│   │   ├── network
│   │   ├── openvpn
│   │   ├── temperature
│   │   ├── volume
│   │   └── wifi
│   ├── lock2.sh
│   └── lock.sh
├── tmux
│   ├── fzf_panes.tmux
│   ├── scripts
│   │   ├── check_and_run_on_activate.sh
│   │   ├── copy_to_clipboard.sh
│   │   ├── layout_builder.sh
│   │   ├── move_session.sh
│   │   ├── move_window_to_session.sh
│   │   ├── new_session.sh
│   │   ├── pane_starship_title.sh
│   │   ├── paste_from_clipboard.sh
│   │   ├── rename_session_prompt.sh
│   │   ├── session_created.sh
│   │   ├── session_manager.py
│   │   ├── switch_session_by_index.sh
│   │   ├── toggle_orientation.sh
│   │   └── update_theme_color.sh
│   └── tmux-status
│       ├── ccusage-today.sh
│       ├── left.sh
│       └── right.sh
└── vbacklight
    ├── vbacklight
    └── vbacklight.c

10 directories, 45 files
```

## .zshrc customizations

Built on [Oh My Zsh](https://ohmyzsh.org) with the `robbyrussell` theme. Beyond the stock template, it adds:

### Plugins
* `git`: git aliases and prompt info (Oh My Zsh built-in)
* `extract`: single `extract <file>` command for any archive type
* `universalarchive`: `ua <file>` to compress into a chosen archive format
* `zsh-syntax-highlighting`: fish-like syntax highlighting as you type (external, needs manual install)
* `zsh-autosuggestions`: history-based command suggestions as you type (external, needs manual install)

### Functions
* `y`: yazi wrapper — launches yazi, and on exit changes the shell's directory to wherever you last were inside yazi (default `yazi` leaves the shell where it started)

