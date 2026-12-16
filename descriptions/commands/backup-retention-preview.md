# Preview backup retention

Run: `bin/control backup-retention-preview [options]`.

Feature: `backup`.

Shows what retention would do with the archives already on the storage, per host and backup type. The command only reads. It creates no folders, archives, job records or notifications and does not contact the hosts.

```sh
bin/control backup-retention-preview --limit server1 -e backup_preview_kind=root
```

Without `--limit` it covers all inventory hosts and archives stored under `localhost`. Use `--limit localhost` for the controller's own configuration. Without `backup_preview_kind` it covers every type in `backup_retention`.

## Result

Each entry has a `decision` and a `reason`:

- `behalten`: stays, for example as the newest, daily, weekly or monthly archive
- `loeschkandidat`: would be removed; `files` lists its SHA-256 checksums
- `geschuetzt`: never removed, for example foreign, changed, linked or incomplete

`exists: false` means there are no backups for this host and type yet. The preview reads every archive in full, which can take a while on slow storage. It stops if the mount marker is missing or a backup is writing to the same target.

The preview describes the current archives. A real run publishes a new archive first and then decides again, so the result can differ. Do not use `--check`; the preview rejects it.

## Sources and maintenance

- `bin/control.d/backup-retention-preview.json`
- `bin/control.d/backup-retention-preview.sh`
- `playbooks/backup/preview_retention.yml`
- `playbooks/backup/tasks/preview.yml`
- `playbooks/backup/tasks/commit.yml`

<details>
<summary>Deutsch</summary>

# Aufbewahrung der Backups anzeigen

Aufruf: `bin/control backup-retention-preview [Optionen]`.

Der Befehl gehört zum Feature `backup`.

Zeigt je Host und Backup-Art, was die Aufbewahrung mit den vorhandenen Archiven tun würde. Der Befehl liest nur. Er legt keine Ordner, Archive, Jobeinträge oder Meldungen an und verbindet sich nicht mit den Hosts.

```sh
bin/control backup-retention-preview --limit server1 -e backup_preview_kind=root
```

Ohne `--limit` gilt er für alle Hosts im Inventory und für Archive unter `localhost`. Für die eigene Konfiguration des Controllers `--limit localhost` verwenden. Ohne `backup_preview_kind` gilt er für alle Arten aus `backup_retention`.

## Ergebnis

Jeder Eintrag hat eine Entscheidung (`decision`) und einen Grund (`reason`):

- `behalten`: bleibt, etwa als neuester Stand oder als Tages-, Wochen- oder Monatsstand
- `loeschkandidat`: würde gelöscht; `files` nennt die SHA-256-Prüfsummen
- `geschuetzt`: wird nie gelöscht, etwa weil fremd, verändert, verlinkt oder unvollständig

`exists: false` heißt, dass es für diesen Host und diese Art noch keine Sicherungen gibt. Die Vorschau liest jedes Archiv vollständig; bei langsamem Speicher kann das dauern. Sie bricht ab, wenn die Mount-Markierung fehlt oder gerade eine Sicherung in dasselbe Ziel schreibt.

Die Vorschau beschreibt den aktuellen Bestand. Ein echter Lauf veröffentlicht zuerst ein neues Archiv und entscheidet danach neu, das Ergebnis kann also abweichen. `--check` nicht verwenden; die Vorschau lehnt es ab.

## Quellen und Pflege

- `bin/control.d/backup-retention-preview.json`
- `bin/control.d/backup-retention-preview.sh`
- `playbooks/backup/preview_retention.yml`
- `playbooks/backup/tasks/preview.yml`
- `playbooks/backup/tasks/commit.yml`

</details>

<details>
<summary>Catalog metadata (JSON)</summary>

```json
{
  "schema_version": 1,
  "kind": "command",
  "ref": "backup-retention-preview",
  "title": "Aufbewahrung der Backups nur anzeigen",
  "documented": true,
  "fields": [
    {
      "id": "targets",
      "label": "Zielhosts oder Gruppen",
      "description": "Hosts oder Gruppen aus dem Inventory. Für den Controller localhost angeben.",
      "type": "array",
      "required": false,
      "sensitive": false,
      "binding": {
        "kind": "option",
        "name": "--limit",
        "separator": ","
      },
      "completion": {
        "source": "inventory.targets"
      }
    }
  ],
  "constraints": [],
  "sources": [
    "bin/control.d/backup-retention-preview.json",
    "bin/control.d/backup-retention-preview.sh",
    "playbooks/backup/preview_retention.yml",
    "playbooks/backup/tasks/preview.yml",
    "playbooks/backup/tasks/commit.yml"
  ],
  "source_hashes": {
    "bin/control.d/backup-retention-preview.json": "eb90fe59d0b7f45d45bfef814270d8e9a76eefea2993583efad976882fc9e2e9",
    "bin/control.d/backup-retention-preview.sh": "f833dd8aeb543ee0cef2b7bb987ca33058ccf027bdf26b01092f5bbb8c8a991b",
    "playbooks/backup/preview_retention.yml": "6f482dcf0c35e0b7955bdf438d3c79fb77e9ef6917f475e0ceb51cd0cfff7939",
    "playbooks/backup/tasks/preview.yml": "9cf6ee618ff062d9b7133e13016471cefa3ca9974e264247e0cc0632dae726f6",
    "playbooks/backup/tasks/commit.yml": "055f5f73f8940fa0615474ffaf808a33e196cdae17045538c27f1fbcf6788304"
  },
  "i18n": {
    "de": {
      "title": "Aufbewahrung der Backups nur anzeigen",
      "description": "# Aufbewahrung der Backups anzeigen\n\nAufruf: `bin/control backup-retention-preview [Optionen]`.\n\nDer Befehl gehört zum Feature `backup`.\n\nZeigt je Host und Backup-Art, was die Aufbewahrung mit den vorhandenen Archiven tun würde. Der Befehl liest nur. Er legt keine Ordner, Archive, Jobeinträge oder Meldungen an und verbindet sich nicht mit den Hosts.\n\n```sh\nbin/control backup-retention-preview --limit server1 -e backup_preview_kind=root\n```\n\nOhne `--limit` gilt er für alle Hosts im Inventory und für Archive unter `localhost`. Für die eigene Konfiguration des Controllers `--limit localhost` verwenden. Ohne `backup_preview_kind` gilt er für alle Arten aus `backup_retention`.\n\n## Ergebnis\n\nJeder Eintrag hat eine Entscheidung (`decision`) und einen Grund (`reason`):\n\n- `behalten`: bleibt, etwa als neuester Stand oder als Tages-, Wochen- oder Monatsstand\n- `loeschkandidat`: würde gelöscht; `files` nennt die SHA-256-Prüfsummen\n- `geschuetzt`: wird nie gelöscht, etwa weil fremd, verändert, verlinkt oder unvollständig\n\n`exists: false` heißt, dass es für diesen Host und diese Art noch keine Sicherungen gibt. Die Vorschau liest jedes Archiv vollständig; bei langsamem Speicher kann das dauern. Sie bricht ab, wenn die Mount-Markierung fehlt oder gerade eine Sicherung in dasselbe Ziel schreibt.\n\nDie Vorschau beschreibt den aktuellen Bestand. Ein echter Lauf veröffentlicht zuerst ein neues Archiv und entscheidet danach neu, das Ergebnis kann also abweichen. `--check` nicht verwenden; die Vorschau lehnt es ab.\n\n## Quellen und Pflege\n\n- `bin/control.d/backup-retention-preview.json`\n- `bin/control.d/backup-retention-preview.sh`\n- `playbooks/backup/preview_retention.yml`\n- `playbooks/backup/tasks/preview.yml`\n- `playbooks/backup/tasks/commit.yml`",
      "fields": {
        "targets": {
          "label": "Zielhosts oder Gruppen",
          "description": "Hosts oder Gruppen aus dem Inventory. Für den Controller localhost angeben."
        }
      }
    },
    "en": {
      "title": "Preview backup retention",
      "description": "# Preview backup retention\n\nRun: `bin/control backup-retention-preview [options]`.\n\nFeature: `backup`.\n\nShows what retention would do with the archives already on the storage, per host and backup type. The command only reads. It creates no folders, archives, job records or notifications and does not contact the hosts.\n\n```sh\nbin/control backup-retention-preview --limit server1 -e backup_preview_kind=root\n```\n\nWithout `--limit` it covers all inventory hosts and archives stored under `localhost`. Use `--limit localhost` for the controller's own configuration. Without `backup_preview_kind` it covers every type in `backup_retention`.\n\n## Result\n\nEach entry has a `decision` and a `reason`:\n\n- `behalten`: stays, for example as the newest, daily, weekly or monthly archive\n- `loeschkandidat`: would be removed; `files` lists its SHA-256 checksums\n- `geschuetzt`: never removed, for example foreign, changed, linked or incomplete\n\n`exists: false` means there are no backups for this host and type yet. The preview reads every archive in full, which can take a while on slow storage. It stops if the mount marker is missing or a backup is writing to the same target.\n\nThe preview describes the current archives. A real run publishes a new archive first and then decides again, so the result can differ. Do not use `--check`; the preview rejects it.\n\n## Sources and maintenance\n\n- `bin/control.d/backup-retention-preview.json`\n- `bin/control.d/backup-retention-preview.sh`\n- `playbooks/backup/preview_retention.yml`\n- `playbooks/backup/tasks/preview.yml`\n- `playbooks/backup/tasks/commit.yml`",
      "fields": {
        "targets": {
          "label": "Target hosts or groups",
          "description": "Inventory hosts or groups to include. Use localhost for the controller."
        }
      }
    }
  }
}
```

</details>
