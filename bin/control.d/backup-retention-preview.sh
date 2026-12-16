#!/usr/bin/env bash
set -euo pipefail
source "${CONTROL_PROJECT_ROOT:?}/lib/control/helpers.sh"
# Direkt starten: Die Vorschau erzeugt weder Joblauf noch Meldung.
SCRIPT_JOBS_CALLBACK=0 ansible-playbook playbooks/backup/preview_retention.yml "$@"
