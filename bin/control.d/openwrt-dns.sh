#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR=${CONTROL_PROJECT_ROOT:?}
source "$ROOT_DIR/bin/control.d/homelab-common.sh"
run_playbook_notified openwrt-dns 'OpenWrt-DNS-Prüfung' "$HOMELAB_ROOT/playbooks/network/openwrt/check_dns.yml" "$@"
