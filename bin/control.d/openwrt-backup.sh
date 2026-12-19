#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR=${CONTROL_PROJECT_ROOT:?}
source "$ROOT_DIR/bin/control.d/homelab-common.sh"
preview=false
args=()
for arg in "$@"; do
  if [[ "$arg" == --retention-preview ]]; then
    preview=true
  else
    args+=("$arg")
  fi
done
if [[ "$preview" == true ]]; then
  for arg in "${args[@]}"; do
    if [[ "$arg" == --check || "$arg" == -C ]]; then
      printf '%s\n' 'Use either --check or --retention-preview.' >&2
      exit 2
    fi
  done
  unset CONTROL_OPERATION_NOTIFICATION_LABEL ALLGM_OPERATION_NOTICE_FILE
  export SCRIPT_JOBS_CALLBACK=0
  run_base openwrt-backup "$HOMELAB_ROOT/playbooks/backup/backup_openwrt.yml" \
    "${args[@]}" -e '{"backup_retention_preview":true}'
  exit
fi
export CONTROL_OPERATION_NOTIFICATION_LABEL='OpenWrt-Sicherung'
run_base openwrt-backup "$HOMELAB_ROOT/playbooks/backup/backup_openwrt.yml" "$@"
