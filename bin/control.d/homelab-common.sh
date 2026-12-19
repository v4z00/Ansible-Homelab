# shellcheck shell=bash
ROOT_DIR=${CONTROL_PROJECT_ROOT:?}
source "$ROOT_DIR/lib/controller_environment.sh"
source "$CONTROL_PROJECT_ROOT/lib/control/helpers.sh"

HOMELAB_ROOT="$CONTROL_PROJECT_ROOT/playbooks/homelab"
export ANSIBLE_ROLES_PATH="$HOMELAB_ROOT/roles:$CONTROL_PROJECT_ROOT/roles${ANSIBLE_ROLES_PATH:+:$ANSIBLE_ROLES_PATH}"
