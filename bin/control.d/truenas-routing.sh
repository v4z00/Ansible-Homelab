#!/usr/bin/env bash
set -euo pipefail
source "${CONTROL_PROJECT_ROOT:?}/bin/control.d/homelab-common.sh"
export CONTROL_OPERATION_NOTIFICATION_LABEL='TrueNAS-Namenszuordnung'
run_base truenas-routing "$HOMELAB_ROOT/playbooks/storage/truenas/configure_routing.yml" "$@"
