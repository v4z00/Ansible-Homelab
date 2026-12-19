#!/usr/bin/env bash
set -euo pipefail
source "${CONTROL_PROJECT_ROOT:?}/bin/control.d/homelab-common.sh"
export CONTROL_OPERATION_NOTIFICATION_LABEL='OpenWrt-Weboberfläche deaktivieren'
run_base openwrt-gui-off "$HOMELAB_ROOT/playbooks/network/openwrt/manage_openwrt_gui.yml" -e state=off "$@"
