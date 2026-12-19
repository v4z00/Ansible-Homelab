#!/usr/bin/env bash
set -euo pipefail
source "${CONTROL_PROJECT_ROOT:?}/bin/control.d/homelab-common.sh"
export CONTROL_OPERATION_NOTIFICATION_LABEL='Zsh-Umgebung'
run_base zsh "$HOMELAB_ROOT/playbooks/zsh.yml" "$@"
