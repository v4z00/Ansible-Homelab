# Back up the controller’s Ansible and Docker configuration

Back up the controller’s Ansible and Docker configuration

Run: `bin/control controller-backup [options]`.

Aliases: `controller-backup`.

Feature: backup. Control checks availability at runtime.

Registry prerequisites:
- `lib/control/helpers.sh`
- `playbooks/backup/backup_controller_configs.yml`

## Sources and exclusions

By default this archives the controller project directory, including local inventory, settings and any credentials stored there. Set `controller_backup_paths` to a list of absolute paths to replace the default, for example to add a Docker configuration directory. The target requires `backup_root` with a `.mount_ok` file. Preview with `--check` is not supported.

SSS secrets are skipped and sources without data fail. [Exclusions, retention and restore](backup.md)

## Parameters

The listed sources define these parameters. Missing documentation is indicated. Defaults are informational. Credentials are omitted.

## Sources and maintenance

- `bin/control.d/controller-backup.json`
- `bin/control.d/controller-backup.sh`
- `lib/control/helpers.sh`

Maintain this description and its source hashes together when the code changes. The database stores a cache.

<details>
<summary>Deutsch</summary>

# Ansible- und Docker-Konfiguration des Controllers sichern

Ansible- und Docker-Konfiguration des Controllers sichern

Aufruf: `bin/control controller-backup [Optionen]`.

Vorhandene Kurzformen: `controller-backup`.

Feature: backup. Die aktuelle Aktivierung prueft weiterhin Control.

Voraussetzungen laut Registry:
- `lib/control/helpers.sh`
- `playbooks/backup/backup_controller_configs.yml`

## Quellen und Ausschlüsse

Standardmäßig wird der Projektordner des Controllers gesichert, einschließlich lokalem Inventory, Einstellungen und dort abgelegter Zugangsdaten. Mit `controller_backup_paths`, einer Liste absoluter Pfade, ersetzt du diese Vorgabe, etwa um einen Docker-Konfigurationsordner aufzunehmen. Das Ziel braucht `backup_root` mit einer Datei `.mount_ok`. Eine Vorschau mit `--check` wird nicht unterstützt.

SSS-Geheimnisse werden übersprungen, Quellen ohne Daten führen zum Fehler. [Ausschlüsse, Aufbewahrung und Wiederherstellung](backup.md)

## Parameter und maschinenlesbarer Vertrag

Die Angaben stammen aus den aufgefuehrten Quellen. Fehlende Erklaerungen sind
als solche markiert. Defaults sind Hinweise und werden nicht automatisch gesetzt.
Vertrauliche Werte werden nicht dokumentiert.

## Quellen und Pflege

- `bin/control.d/controller-backup.json`
- `bin/control.d/controller-backup.sh`
- `lib/control/helpers.sh`

Diese Datei ist die Pflegequelle fuer Mensch und Add-on. Bei Codeaenderungen
Beschreibung und Quellhashs gemeinsam pruefen. Die Datenbank ist nur Cache.

</details>

<details>
<summary>Catalog metadata (JSON)</summary>

```json
{
  "schema_version": 1,
  "kind": "command",
  "ref": "controller-backup",
  "title": "Ansible- und Docker-Konfiguration des Controllers sichern",
  "documented": true,
  "fields": [
    {
      "id": "targets",
      "label": "targets",
      "description": "Inventory-Hosts/-Gruppen als Ansible --limit. Fachliche Pruefungen bleiben aktiv.",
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
    },
    {
      "id": "check",
      "label": "check",
      "description": "Ansible-Check-Mode anfordern. Ob Aktionen diesen vollstaendig unterstuetzen, bestimmt das Playbook.",
      "type": "boolean",
      "required": false,
      "sensitive": false,
      "binding": {
        "kind": "flag",
        "name": "--check"
      }
    }
  ],
  "constraints": [],
  "sources": [
    "bin/control.d/controller-backup.json",
    "bin/control.d/controller-backup.sh",
    "lib/control/helpers.sh"
  ],
  "source_hashes": {
    "bin/control.d/controller-backup.json": "d7a858a2874d8162599e80ae62530131d1001c2de45ae2112e4aef6624149551",
    "bin/control.d/controller-backup.sh": "97e4dae82f843db0c3739f384b9261a1be765c162f907a6b8b1cab201cef548f",
    "lib/control/helpers.sh": "0e85c228bff745eb7ca81fa523a35588d5e935b83a976a66844f738ee119de6b"
  },
  "i18n": {
    "de": {
      "title": "Ansible- und Docker-Konfiguration des Controllers sichern",
      "description": "# Ansible- und Docker-Konfiguration des Controllers sichern\n\nAnsible- und Docker-Konfiguration des Controllers sichern\n\nAufruf: `bin/control controller-backup [Optionen]`.\n\nVorhandene Kurzformen: `controller-backup`.\n\nFeature: backup. Die aktuelle Aktivierung prueft weiterhin Control.\n\nVoraussetzungen laut Registry:\n- `lib/control/helpers.sh`\n- `playbooks/backup/backup_controller_configs.yml`\n\n## Quellen und Ausschlüsse\n\nStandardmäßig wird der Projektordner des Controllers gesichert, einschließlich lokalem Inventory, Einstellungen und dort abgelegter Zugangsdaten. Mit `controller_backup_paths`, einer Liste absoluter Pfade, ersetzt du diese Vorgabe, etwa um einen Docker-Konfigurationsordner aufzunehmen. Das Ziel braucht `backup_root` mit einer Datei `.mount_ok`. Eine Vorschau mit `--check` wird nicht unterstützt.\n\nSSS-Geheimnisse werden übersprungen, Quellen ohne Daten führen zum Fehler. [Ausschlüsse, Aufbewahrung und Wiederherstellung](backup.md)\n\n## Parameter und maschinenlesbarer Vertrag\n\nDie Angaben stammen aus den aufgefuehrten Quellen. Fehlende Erklaerungen sind\nals solche markiert. Defaults sind Hinweise und werden nicht automatisch gesetzt.\nVertrauliche Werte werden nicht dokumentiert.\n\n## Quellen und Pflege\n\n- `bin/control.d/controller-backup.json`\n- `bin/control.d/controller-backup.sh`\n- `lib/control/helpers.sh`\n\nDiese Datei ist die Pflegequelle fuer Mensch und Add-on. Bei Codeaenderungen\nBeschreibung und Quellhashs gemeinsam pruefen. Die Datenbank ist nur Cache.",
      "fields": {
        "targets": {
          "label": "targets",
          "description": "Inventory-Hosts/-Gruppen als Ansible --limit. Fachliche Pruefungen bleiben aktiv."
        },
        "check": {
          "label": "check",
          "description": "Ansible-Check-Mode anfordern. Ob Aktionen diesen vollstaendig unterstuetzen, bestimmt das Playbook."
        }
      }
    },
    "en": {
      "title": "Back up the controller’s Ansible and Docker configuration",
      "description": "# Back up the controller’s Ansible and Docker configuration\n\nBack up the controller’s Ansible and Docker configuration\n\nRun: `bin/control controller-backup [options]`.\n\nAliases: `controller-backup`.\n\nFeature: backup. Control checks availability at runtime.\n\nRegistry prerequisites:\n- `lib/control/helpers.sh`\n- `playbooks/backup/backup_controller_configs.yml`\n\n## Sources and exclusions\n\nBy default this archives the controller project directory, including local inventory, settings and any credentials stored there. Set `controller_backup_paths` to a list of absolute paths to replace the default, for example to add a Docker configuration directory. The target requires `backup_root` with a `.mount_ok` file. Preview with `--check` is not supported.\n\nSSS secrets are skipped and sources without data fail. [Exclusions, retention and restore](backup.md)\n\n## Parameters\n\nThe listed sources define these parameters. Missing documentation is indicated. Defaults are informational. Credentials are omitted.\n\n## Sources and maintenance\n\n- `bin/control.d/controller-backup.json`\n- `bin/control.d/controller-backup.sh`\n- `lib/control/helpers.sh`\n\nMaintain this description and its source hashes together when the code changes. The database stores a cache.",
      "fields": {
        "targets": {
          "label": "Target hosts or groups",
          "description": "Limit Ansible to the selected inventory hosts or groups. The playbook still applies its own checks."
        },
        "check": {
          "label": "Check mode",
          "description": "Request Ansible check mode. Coverage depends on the playbook."
        }
      }
    }
  }
}
```

</details>
