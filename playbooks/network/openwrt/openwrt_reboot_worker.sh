#!/usr/bin/env bash
set -euo pipefail
export CONTROL_PROJECT_ROOT=$1
status=$2
shift 2
trap 'printf "%s\n" "$?" > "$status"' EXIT
source "$CONTROL_PROJECT_ROOT/bin/control.d/homelab-common.sh"
run_playbook_notified openwrt-reboot "OpenWrt-Neustart" \
  "$HOMELAB_ROOT/playbooks/network/openwrt/openwrt_reboot.yml" "$@" -e openwrt_reboot_approved=true
