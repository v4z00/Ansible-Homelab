#!/usr/bin/env bash
set -euo pipefail
source "${CONTROL_PROJECT_ROOT:?}/bin/control.d/homelab-common.sh"
root=$CONTROL_PROJECT_ROOT
playbook="$HOMELAB_ROOT/playbooks/network/openwrt/openwrt_reboot.yml"
approved=false
scheduled=${CONTROL_SCHEDULE_AUTOMATIC:-0}
preview=false
has_limit=false
args=()
for arg in "$@"; do
  case "$arg" in
    --confirm-approved) approved=true; continue ;;
    --check|-C|--syntax-check|--list-hosts|--list-tasks|--list-tags) preview=true ;;
    --limit|--limit=*|-l|-l?*) has_limit=true ;;
  esac
  args+=("$arg")
done
if [[ $scheduled == 1 && $has_limit == false ]]; then
  args=(--limit openwrt_router ${args[@]+"${args[@]}"})
  has_limit=true
fi
if [[ $preview == true ]]; then
  run_playbook_logged openwrt-reboot "$playbook" "${args[@]}"
  exit
fi
if [[ $has_limit != true || ($approved != true && $scheduled != 1) ]]; then
  printf '%s\n' 'Neustart braucht Einzelfreigabe für Ziel und Zeitpunkt, --limit und --confirm-approved.' >&2
  exit 2
fi
prepare_playbook_targets "$playbook" false "${args[@]}"
command -v tmux >/dev/null || { echo 'OpenWrt-Neustart benötigt tmux. Auf Debian: apt-get install tmux' >&2; exit 2; }
session=ansible-openwrt-reboot
mkdir -p "$root/logs"
status=$(mktemp "$root/logs/openwrt-reboot-exit.XXXXXXXX")
# Eindeutige Sitzung pro Controllerbenutzer.
worker="$HOMELAB_ROOT/playbooks/network/openwrt/openwrt_reboot_worker.sh"
if ! id=$(tmux new-session -d -P -F '#{session_id}' -s "$session" -c "$root" /bin/bash "$worker" "$root" "$status" "${args[@]}"); then
  rm -f -- "$status"
  echo "Start fehlgeschlagen. Laufende Sitzung öffnen: tmux attach -t $session" >&2
  exit 1
fi
printf 'OpenWrt-Neustart läuft in tmux. Verbinden: tmux attach -t %s\n' "$session"
if [[ $scheduled != 1 && -t 0 && -t 1 && -z ${TMUX:-} ]]; then
  tmux attach-session -t "$id" || true
  if [[ ! -s "$status" ]] && tmux has-session -t "$id" 2>/dev/null; then
    echo "Sitzung gelöst. Der Neustart läuft weiter."
    exit 0
  fi
fi
# Bei SSH-Abbruch arbeitet tmux weiter.
while [[ ! -s "$status" ]] && tmux has-session -t "$id" 2>/dev/null; do sleep 1; done
if ! read -r result < "$status"; then
  echo "Sitzung ohne Abschlussstatus beendet. Logs unter $root/logs prüfen." >&2
  exit 1
fi
rm -f -- "$status"
exit "$result"
