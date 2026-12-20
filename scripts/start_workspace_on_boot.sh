#!/usr/bin/env bash
set -euo pipefail

###############################################################################
# CONFIG
###############################################################################

LABOR_SCRIPT="$HOME/Workspace/000000_scripts/start_labor.sh"
#LABOR_WS_PATH="$HOME/Workspace/USVWidgets"
#LABOR_WS_PATH="$HOME/Workspace/MarineVesselModels"
#LABOR_WS_PATH="$HOME/Workspace/ROS1_wit"
LABOR_WS_PATH="$HOME/Workspace/navigation2_ws"
MAIN_SESSION="workspace"

# Run the tested source checkout directly in an interactive tmux window.
DSH_REPO="$HOME/Workspace/deepseek-harness-0.3.0-rc.4"
DSH_NODE_BIN="$HOME/.nvm/versions/node/v24.23.0/bin"
DSH_PORT=3080
DSH_ONLY=false
if [[ "${1-}" == "--dsh-only" ]]; then
  DSH_ONLY=true
  shift
fi

usage() {
  cat <<'EOF'
Usage:
  start_workspace_on_boot.sh [--dsh-only] [-p workspace_path]

Options:
  --dsh-only          Start DSH only; do not launch labor tools or attach tmux.
  -p workspace_path   Workspace path to pass to labor script. Overrides config.
  -h                  Show this help message.
EOF
}

while getopts ":p:h" opt; do
  case "$opt" in
    p) LABOR_WS_PATH="$OPTARG" ;;
    h) usage; exit 0 ;;
    \?) echo "错误：未知选项 -$OPTARG" >&2; usage; exit 2 ;;
    :)  echo "错误：选项 -$OPTARG 需要一个参数。" >&2; usage; exit 2 ;;
  esac
done
shift $((OPTIND-1))

# Session ordering hooks rename workspace to names such as 1-workspace.
# Keep the stable session id so later renames do not retarget commands.
main_target=""
while read -r session_id session_name; do
  if [[ "$session_name" == "$MAIN_SESSION" ]] || {
    [[ "${session_name%%-*}" =~ ^[0-9]+$ ]] &&
    [[ "${session_name#*-}" == "$MAIN_SESSION" ]]
  }; then
    main_target="$session_id"
    break
  fi
done < <(tmux list-sessions -F '#{session_id} #{session_name}' 2>/dev/null || true)

if [[ -z "$main_target" ]]; then
  main_target="$(tmux new-session -d -P -F '#{session_id}' -s "$MAIN_SESSION" -c "$HOME/Workspace")"
  if [[ "$DSH_ONLY" != true ]]; then
    printf -v workspace_cd 'cd %q' "$HOME/Workspace"
    tmux send-keys -t "$main_target" "$workspace_cd" C-m
    tmux send-keys -t "$main_target" C-l
    tmux send-keys -t "$main_target" "task next" C-m
  fi
fi

# Also start DSH when the workspace exists but its previous DSH process exited.
# Never interrupt an existing listener or launch a second instance onto its port.
dtc_env=()
dsh_listener="$(ss -H -ltn "sport = :$DSH_PORT")"
if [[ -n "$dsh_listener" ]]; then
  printf '[INFO] Port %s is already in use; skipping another DSH launch.\n' "$DSH_PORT"
else
  if [[ ! -d "$DSH_REPO" ]]; then
    printf '[ERROR] DSH checkout not found: %s\n' "$DSH_REPO" >&2
    exit 1
  fi
  if [[ ! -x "$DSH_NODE_BIN/node" || ! -x "$DSH_NODE_BIN/corepack" ]]; then
    printf '[ERROR] Missing pinned DSH toolchain in %s\n' "$DSH_NODE_BIN" >&2
    exit 1
  fi
  dsh_window="$(tmux new-window -d -P -F '#{window_id}' -t "$main_target" -n dsh-web -c "$DSH_REPO")"
  # Select Node in the receiving shell without changing the user's nvm default.
  printf -v dsh_start 'env PATH=%q:"$PATH"' "$DSH_NODE_BIN"
  if [[ -n "${DSH_UPGRADE_TRANSACTION-}" ]]; then
    printf -v dsh_start '%s DSH_UPGRADE_TRANSACTION=%q' "$dsh_start" "$DSH_UPGRADE_TRANSACTION"
  fi
  printf -v dsh_start '%s %q pnpm@11.28.5 dsh web --port %q' "$dsh_start" "$DSH_NODE_BIN/corepack" "$DSH_PORT"
  if [[ $DSH_PORT == 3080 && -x "$HOME/.local/bin/dtc" ]]; then
    if "$HOME/.local/bin/dtc" --prepare-web; then
      printf -v dsh_start '%s | %q --web-output' "$dsh_start" "$HOME/.local/bin/dtc"
      dtc_env=(-e DTC_WAIT_FOR_WEB=1)
    else
      printf '[WARN] DTC automatic login unavailable; use the Web launch URL.\n' >&2
    fi
  fi
  tmux send-keys -t "$dsh_window" "$dsh_start" C-m
fi

if [[ "$DSH_ONLY" == true ]]; then
  exit 0
fi

if [[ -x "$LABOR_SCRIPT" ]]; then
  "$LABOR_SCRIPT" -p "$LABOR_WS_PATH"
else
  tmux send-keys -t "$main_target" \
    "echo '[WARN] Labor script not found or not executable: $LABOR_SCRIPT'" C-m
fi

tmux run-shell "~/.config/tmux/scripts/move_session.sh right"

# Keep the existing labor session ordering. Never send keys into a live client.
attach_target=2
start_dtc() {
  local id name dir="$LABOR_WS_PATH"
  while read -r id name; do
    if [[ $name =~ ^([0-9]+-)?dsh$ ]]; then
      attach_target="$id"
      return 0
    fi
  done < <(tmux list-sessions -F '#{session_id} #{session_name}')
  if [[ ! -x "$HOME/.local/bin/dtc" ]]; then
    printf '[WARN] DTC not found or not executable: %s\n' "$HOME/.local/bin/dtc" >&2
    return 0
  fi
  [[ -d "$dir" ]] || dir="$HOME/Workspace"
  if id="$(tmux new-session -d -P -F '#{session_id}' -s dsh -n dtc "${dtc_env[@]}" -c "$dir" "$HOME/.local/bin/dtc" --cwd "$dir")"; then
    attach_target="$id"
  else
    printf '[WARN] Could not start the dsh tmux session.\n' >&2
  fi
}
start_dtc
tmux attach -t "$attach_target"
