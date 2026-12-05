# Send the backup completion report

`playbooks/backup/notify.yml` queues the report using Allgm's `backup` route.
Mail is the default. ntfy and Telegram can be added when configured.
Configured legacy Telegram delivery and
`tls_validate_certs.backup_telegram_notification` carry forward.

[Notification settings](../configurations/notifications.md)

<details>
<summary>Deutsch</summary>

# Backup-Abschlussbericht versenden

`playbooks/backup/notify.yml` nutzt die Allgm-Route `backup` in der
Controller-Warteschlange. Standard ist Mail. ntfy und Telegram lassen sich
nach Einrichtung zuordnen. Bestehende Telegram-Zustellungen und
`tls_validate_certs.backup_telegram_notification` gelten weiter.

[Benachrichtigungseinstellungen](../configurations/notifications.md)

</details>

<details>
<summary>Catalog metadata (JSON)</summary>

```json
{
  "schema_version": 1,
  "kind": "playbook",
  "ref": "playbooks/backup/notify.yml",
  "title": "Playbook playbooks/backup/notify.yml",
  "documented": false,
  "fields": [],
  "constraints": [],
  "sources": [
    "playbooks/backup/notify.yml"
  ],
  "source_hashes": {
    "playbooks/backup/notify.yml": "893db2f290e04b756cb98a5ccb08f018cac84c671a91defd3a0dac2395f57735"
  },
  "i18n": {
    "de": {
      "title": "Playbook playbooks/backup/notify.yml",
      "description": "# Backup-Abschlussbericht versenden\n\n`playbooks/backup/notify.yml` nutzt die Allgm-Route `backup` in der\nController-Warteschlange. Standard ist Mail. ntfy und Telegram lassen sich\nnach Einrichtung zuordnen. Bestehende Telegram-Zustellungen und\n`tls_validate_certs.backup_telegram_notification` gelten weiter.\n\n[Benachrichtigungseinstellungen](../configurations/notifications.md)",
      "fields": {}
    },
    "en": {
      "title": "Playbook playbooks/backup/notify.yml",
      "description": "# Send the backup completion report\n\n`playbooks/backup/notify.yml` queues the report using Allgm's `backup` route.\nMail is the default. ntfy and Telegram can be added when configured.\nConfigured legacy Telegram delivery and\n`tls_validate_certs.backup_telegram_notification` carry forward.\n\n[Notification settings](../configurations/notifications.md)",
      "fields": {}
    }
  }
}
```

</details>
