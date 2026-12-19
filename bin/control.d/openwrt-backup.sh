#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR=${CONTROL_PROJECT_ROOT:?}
source "$ROOT_DIR/bin/control.d/homelab-common.sh"
export CONTROL_OPERATION_NOTIFICATION_LABEL='OpenWrt-Sicherung'
run_base openwrt-backup "$HOMELAB_ROOT/playbooks/backup/backup_openwrt.yml" "$@"
