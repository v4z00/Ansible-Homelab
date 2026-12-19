# OpenWrt backup / OpenWrt-Sicherung

Set `features.openwrt_backup: true` and configure Allgm's `backup_root` as an
exact writable mount. `features.backup` controls Allgm's own backups and does
not activate or disable this add-on. Run `bin/control openwrt-backup --limit AP`.
With `--check`, the command validates the target and installed interface without
connecting to a router or checking or writing the backup mount.

The collector reads `sysupgrade -b` and the installed package list over Allgm's
trusted SSH command. Allgm validates and publishes both files and applies its
verified retention under `Confbackups/openwrt/autobackup/INVENTORY_HOST/`. A
failed router leaves no published backup; independent routers continue, and
the final result stays failed. Use the existing Allgm operation notification
settings for ntfy/mail.

Use `bin/control openwrt-backup --limit AP --retention-preview` to review
the current retained, protected and eligible backups without connecting to
the router, creating backups or deleting files. On a root-owned CIFS share,
configure the [Allgm SMB opt-in](https://github.com/v4z00/Ansible-Allgm/blob/staging/descriptions/commands/backup.md).
Automatic retention then requires private local receipts for this controller,
mount, router and kind; old or manual backups without a receipt are protected.
To leave all backups untouched during an isolated live test, disable
`backup_retention_enabled` before collecting.

For a 23:00 backup window, add a separate `openwrt-backup` schedule in
Allgm with `args: ['--limit', 'openwrt_router']` and
`cron: {minute: '0', hour: '23', weekday: '*'}`. Enable `features.schedules`
and `features.openwrt_backup` and preview using `bin/control schedules --check`.
The Linux `backup` job has its own target selection and job name. The two
jobs can run concurrently if set for the same minute; the Linux job does not
start the OpenWrt collector.

Allgm 1.1.12's A0 SSH interface accepts only `USER@HOST` and a remote command.
An inventory port or absolute private-key path is supported when it matches
the effective controller OpenSSH configuration for that destination (`Port`,
one `IdentityFile`, and `IdentitiesOnly yes` if a key is specified). These
values are verified locally with `ssh -G`; inventory SSH arguments are not
passed through. If a custom port or key was configured only in inventory, add
the matching controller SSH settings before enabling this command. Strict
host-key checking applies to every router connection; an unknown host or a
changed key is an error.

<details>
<summary>Catalog metadata (JSON)</summary>

```json
{
  "schema_version": 1,
  "kind": "command",
  "ref": "openwrt-backup",
  "title": "OpenWrt-Sicherung",
  "documented": true,
  "fields": [
    {
      "id": "retention_preview",
      "label": "Aufbewahrungsvorschau",
      "description": "Bestehende Stände ohne Routerverbindung und Löschung prüfen.",
      "type": "boolean",
      "required": false,
      "sensitive": false,
      "binding": {
        "kind": "flag",
        "name": "--retention-preview"
      }
    }
  ],
  "sources": [
    "bin/control.d/openwrt-backup.json",
    "bin/control.d/openwrt-backup.sh",
    "playbooks/homelab/playbooks/backup/backup_openwrt.yml",
    "playbooks/homelab/playbooks/backup/tasks/openwrt_collect.yml",
    "playbooks/homelab/playbooks/backup/tasks/openwrt_router.yml",
    "scripts/trusted_source.py"
  ],
  "source_hashes": {
    "bin/control.d/openwrt-backup.json": "f843bd7816e3633d3064ea8a1ebc7e652a78cb7954f693fea071e8d328faa094",
    "bin/control.d/openwrt-backup.sh": "12735bece4f7c92a05665d229b9bde737ce708b92cd7c4b685ae1344d5dddc3b",
    "playbooks/homelab/playbooks/backup/backup_openwrt.yml": "3b6b1a2eb4532c24f2e39644926d3ffc2b296c6778b768a9603092eb6f771a0a",
    "playbooks/homelab/playbooks/backup/tasks/openwrt_collect.yml": "926c90a69074fa11be7a57d6fdd6f08ab1b625beb590f3f56e71d77a37862ecf",
    "playbooks/homelab/playbooks/backup/tasks/openwrt_router.yml": "5dcac01442ab4965659d9d6bf787cb3b17df32a353dba0b3b27ad331368bd95a",
    "scripts/trusted_source.py": "5e296ea2f11789ab3aad45cf8a2b884e4d74abdd4c9145302642c905b83ef8af"
  },
  "i18n": {
    "de": {
      "title": "OpenWrt-Sicherung",
      "description": "OpenWrt-Sicherung auf dem gemeinsamen Allgm-Ziel.",
      "fields": {
        "retention_preview": {
          "label": "Aufbewahrungsvorschau",
          "description": "Stände prüfen, ohne den Router zu verbinden oder Daten zu löschen."
        }
      }
    },
    "en": {
      "title": "OpenWrt backup",
      "description": "Back up OpenWrt to the shared Allgm destination.",
      "fields": {
        "retention_preview": {
          "label": "Retention preview",
          "description": "Check existing backups without connecting to a router or deleting data."
        }
      }
    }
  }
}
```

</details>
