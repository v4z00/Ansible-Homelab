#!/usr/bin/env bash
set -euo pipefail
source "${CONTROL_PROJECT_ROOT:?}/bin/control.d/homelab-common.sh"
run_playbook_logged openwrt-config-diff "$HOMELAB_ROOT/playbooks/network/openwrt/openwrt_compare.yaml" "$@"
