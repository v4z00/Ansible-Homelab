# Playbook playbooks/backup/preview_retention.yml

Shows retention decisions for existing backups without changing the storage. Start it with [`bin/control backup-retention-preview`](../commands/backup-retention-preview.md).

## Parameters

- `backup_preview_kind`: limits the preview to one backup type. Default: every type in `backup_retention`.

## Sources and maintenance

- `playbooks/backup/preview_retention.yml`
- `playbooks/backup/tasks/preview.yml`
- `playbooks/backup/tasks/commit.yml`

<details>
<summary>Deutsch</summary>

# Playbook playbooks/backup/preview_retention.yml

Zeigt die Aufbewahrungsentscheidungen für vorhandene Sicherungen, ohne den Speicher zu ändern. Start über [`bin/control backup-retention-preview`](../commands/backup-retention-preview.md).

## Parameter

- `backup_preview_kind`: beschränkt die Vorschau auf eine Backup-Art. Standard: alle Arten aus `backup_retention`.

## Quellen und Pflege

- `playbooks/backup/preview_retention.yml`
- `playbooks/backup/tasks/preview.yml`
- `playbooks/backup/tasks/commit.yml`

</details>

<details>
<summary>Catalog metadata (JSON)</summary>

```json
{
  "schema_version": 1,
  "kind": "playbook",
  "ref": "playbooks/backup/preview_retention.yml",
  "title": "Playbook playbooks/backup/preview_retention.yml",
  "documented": true,
  "fields": [],
  "constraints": [],
  "sources": [
    "playbooks/backup/preview_retention.yml",
    "playbooks/backup/tasks/preview.yml",
    "playbooks/backup/tasks/commit.yml"
  ],
  "source_hashes": {
    "playbooks/backup/preview_retention.yml": "6f482dcf0c35e0b7955bdf438d3c79fb77e9ef6917f475e0ceb51cd0cfff7939",
    "playbooks/backup/tasks/preview.yml": "9cf6ee618ff062d9b7133e13016471cefa3ca9974e264247e0cc0632dae726f6",
    "playbooks/backup/tasks/commit.yml": "055f5f73f8940fa0615474ffaf808a33e196cdae17045538c27f1fbcf6788304"
  },
  "i18n": {
    "de": {
      "title": "Playbook playbooks/backup/preview_retention.yml",
      "description": "# Playbook playbooks/backup/preview_retention.yml\n\nZeigt die Aufbewahrungsentscheidungen für vorhandene Sicherungen, ohne den Speicher zu ändern. Start über [`bin/control backup-retention-preview`](../commands/backup-retention-preview.md).\n\n## Parameter\n\n- `backup_preview_kind`: beschränkt die Vorschau auf eine Backup-Art. Standard: alle Arten aus `backup_retention`.\n\n## Quellen und Pflege\n\n- `playbooks/backup/preview_retention.yml`\n- `playbooks/backup/tasks/preview.yml`\n- `playbooks/backup/tasks/commit.yml`",
      "fields": {}
    },
    "en": {
      "title": "Playbook playbooks/backup/preview_retention.yml",
      "description": "# Playbook playbooks/backup/preview_retention.yml\n\nShows retention decisions for existing backups without changing the storage. Start it with [`bin/control backup-retention-preview`](../commands/backup-retention-preview.md).\n\n## Parameters\n\n- `backup_preview_kind`: limits the preview to one backup type. Default: every type in `backup_retention`.\n\n## Sources and maintenance\n\n- `playbooks/backup/preview_retention.yml`\n- `playbooks/backup/tasks/preview.yml`\n- `playbooks/backup/tasks/commit.yml`",
      "fields": {}
    }
  }
}
```

</details>
