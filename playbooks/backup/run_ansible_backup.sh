#!/usr/bin/env bash
set -uo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "${ROOT_DIR}" || exit
EXTRA_ARGS=("$@")
PLAYBOOK_RUNNER=ansible-playbook
JOBS_DATABASE=''
# SCRIPT_JOBS_CALLBACK=0 schaltet wie in Allgm die zentrale Erfassung ab.
if [[ "${SCRIPT_JOBS_CALLBACK:-1}" != 0 && -f config/script_jobs_controller.json && -f lib/control/helpers.sh ]]; then
    export CONTROL_PROJECT_ROOT="${ROOT_DIR}"
    source lib/control/helpers.sh
    PLAYBOOK_RUNNER=run_playbook_with_jobs
    JOBS_DATABASE=$(python3 -c 'import json; print(json.load(open("config/script_jobs_controller.json"))["database"])') || exit 1
fi

log_message() {
    printf '\033[1;36m[%s]\033[0m %b\n' "$(date +'%H:%M:%S')" "$1"
}

record_inventory_failure() {
    [[ -n "$JOBS_DATABASE" ]] || return 0
    record_control_failure ansible:backup-inventory "$1" "$2"
}

work_dir=$(mktemp -d) || exit 1
trap 'rm -rf -- "${work_dir}"' EXIT

preview=false
for i in "${!EXTRA_ARGS[@]}"; do
    case "${EXTRA_ARGS[i]}" in
        -C|--check) preview=true; EXTRA_ARGS[i]=--list-hosts ;;
        --list-hosts|--list-tasks|--list-tags|--syntax-check) preview=true ;;
    esac
done

run_job() {
    local name=$1
    local playbook="playbooks/backup/$2"
    local hosts exit_code log_file receipt

    log_message "Starte Backup: \033[1;33m${name}\033[0m ..."
    if "${preview}"; then
        ansible-playbook "$playbook" "${EXTRA_ARGS[@]}" || OVERALL_FAILED=1
        return 0
    fi

    if ! hosts=$(ansible-playbook "$playbook" "${EXTRA_ARGS[@]}" --list-hosts); then
        log_message "❌ ${name}: Inventory-Fehler"
        SUMMARY+=$'\n'"❌ ${name}: Inventory-Fehler"
        record_inventory_failure "$name" 'Inventory konnte nicht gelesen werden.' || return 1
        OVERALL_FAILED=1
        return 0
    fi
    if ! printf '%s\n' "${hosts}" | awk '/^[[:space:]]*hosts \([1-9][0-9]*\):/ { found = 1 } END { exit !found }'; then
        log_message "❌ ${name}: Keine Zielhosts"
        SUMMARY+=$'\n'"❌ ${name}: Keine Zielhosts"
        record_inventory_failure "$name" 'Keine Zielhosts fuer diesen Backupteil.' || return 1
        OVERALL_FAILED=1
        return 0
    fi

    mkdir -p logs || return 1
    log_file="logs/backup-$(date -u +'%Y%m%dT%H%M%SZ')-${2%.*}.log"
    receipt="${work_dir}/$2.published"
    if ANSIBLE_LOG_PATH="${ROOT_DIR}/${log_file}" ANSIBLE_BACKUP_RECEIPT="$receipt" \
        "$PLAYBOOK_RUNNER" "$playbook" "${EXTRA_ARGS[@]}"; then
        if [[ -s "$receipt" ]]; then
            log_message "✅ ${name}: \033[1;32mOK\033[0m"
            SUMMARY+=$'\n'"✅ ${name}: Erfolgreich"
            return 0
        fi
        log_message "❌ ${name}: Kein veroeffentlichtes Archiv"
        SUMMARY+=$'\n'"❌ ${name}: Kein veroeffentlichtes Archiv"
        record_inventory_failure "$name" 'Kein veroeffentlichtes Archiv bestaetigt.' || return 1
    else
        exit_code=$?
        log_message "❌ ${name}: Ansible Error (Exit ${exit_code})"
        SUMMARY+=$'\n'"❌ ${name}: Fehlgeschlagen (Exit ${exit_code})"
    fi
    OVERALL_FAILED=1
}

OVERALL_FAILED=0
SUMMARY=""
TIMESTAMP=$(date +'%Y-%m-%d %H:%M:%S')
log_message "--- Starte Backup-Zyklus ---"

run_job "Cron-Jobs" "backup_cron.yml" || OVERALL_FAILED=1
run_job "FSTAB" "backup_fstab.yml" || OVERALL_FAILED=1
run_job "OpenWrt" "backup_openwrt.yml" || OVERALL_FAILED=1
run_job "Skripte" "backup_scripte.yaml" || OVERALL_FAILED=1
run_job "Proxmox /root" "backup_proxmox_root.yml" || OVERALL_FAILED=1
run_job "Bond-Monitor" "backup_bond_monitor.yml" || OVERALL_FAILED=1
run_job "Zertifikatsdateien" "backup_certificates.yml" || OVERALL_FAILED=1

if "${preview}"; then
    log_message "--- Vorschau beendet ---"
    exit "${OVERALL_FAILED}"
fi

FINAL_STATUS="ERFOLGREICH"
if [[ ${OVERALL_FAILED} -ne 0 ]]; then
    FINAL_STATUS="FEHLERHAFT"
fi

summary_file="${work_dir}/summary.txt"
printf 'Ansible Backup Report\n%s\nStatus: %s\n%s\n' \
    "${TIMESTAMP}" "${FINAL_STATUS}" "${SUMMARY}" > "${summary_file}"

if [[ "$PLAYBOOK_RUNNER" == ansible-playbook ]] ||
    { declare -F operation_notification_enabled >/dev/null && operation_notification_enabled; }; then
    if ! ansible-playbook playbooks/backup/notify.yml \
        -e "backup_summary_file=${summary_file}"; then
        log_message "❌ Backup-Benachrichtigung fehlgeschlagen."
        OVERALL_FAILED=1
    fi
else
    log_message 'Backup-Ergebnisse gespeichert; Versand mit der zentralen Job-Zusammenfassung.'
fi

log_message "--- Ende (Status: ${FINAL_STATUS}) ---"
exit "${OVERALL_FAILED}"
