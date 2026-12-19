#!/usr/bin/env bash
set -euo pipefail
source "${CONTROL_PROJECT_ROOT:?}/bin/control.d/homelab-common.sh"
export CONTROL_OPERATION_NOTIFICATION_LABEL='OpenWrt-MAC-VLANs'
run_base openwrt-mac-vlans "$HOMELAB_ROOT/playbooks/network/openwrt/configure_mac_vlans.yml" "$@"
