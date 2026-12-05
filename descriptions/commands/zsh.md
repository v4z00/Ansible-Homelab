# Deploy Zsh Command Center

Deploy Zsh Command Center

Run: `bin/control zsh [options]`.

Aliases: `zsh-deploy`.

Feature: zsh. Control checks availability at runtime.

Registry prerequisites:
- `lib/control/helpers.sh`
- `playbooks/zsh.yml`

## Parameters

The listed sources define these parameters. Missing documentation is indicated. Defaults are informational. Credentials are omitted.

Use `bin/control zsh --limit HOST --check` to preview a deployment. An existing `.oh-my-zsh` path skips the installer. Fresh installations use the commit-pinned installer after SHA-256 verification. Powerlevel10k uses a pinned commit, and explicit TLS opt-outs produce a warning. [Zsh variables and pin updates](../playbooks/playbooks__zsh.md#parameters)

## Sources and maintenance

- `bin/control.d/zsh.json`
- `bin/control.d/zsh.sh`
- `lib/control/helpers.sh`

Maintain this description and its source hashes together when the code changes. The database stores a cache.

<details>
<summary>Deutsch</summary>

# Zsh Command Center ausrollen

Zsh Command Center ausrollen

Aufruf: `bin/control zsh [Optionen]`.

Vorhandene Kurzformen: `zsh-deploy`.

Feature: zsh. Die aktuelle Aktivierung prueft weiterhin Control.

Voraussetzungen laut Registry:
- `lib/control/helpers.sh`
- `playbooks/zsh.yml`

## Parameter und maschinenlesbarer Vertrag

Die Angaben stammen aus den aufgefuehrten Quellen. Fehlende Erklaerungen sind
als solche markiert. Defaults sind Hinweise und werden nicht automatisch gesetzt.
Vertrauliche Werte werden nicht dokumentiert.

Mit `bin/control zsh --limit HOST --check` lässt sich ein Deployment vorab prüfen. Ist `.oh-my-zsh` vorhanden, wird der Installer übersprungen. Neuinstallationen verwenden den per Commit festgelegten und mit SHA-256 geprüften Installer. Powerlevel10k verwendet einen festen Commit. Explizite TLS-Ausnahmen erzeugen eine Warnung. [Zsh-Variablen und Versionspflege](../playbooks/playbooks__zsh.md#parameter-und-maschinenlesbarer-vertrag)

## Quellen und Pflege

- `bin/control.d/zsh.json`
- `bin/control.d/zsh.sh`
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
  "ref": "zsh",
  "title": "Zsh Command Center ausrollen",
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
    "bin/control.d/zsh.json",
    "bin/control.d/zsh.sh",
    "lib/control/helpers.sh"
  ],
  "source_hashes": {
    "bin/control.d/zsh.json": "62f4e8db8a03050550f1669805c8f2af3c43b7cc19f9511de95bf36b9ce2e21b",
    "bin/control.d/zsh.sh": "9b3981271ee1b03e6c5ce55c4e6c93635311541772282c2934f239c984edcada",
    "lib/control/helpers.sh": "644e7a990aceeb484bd38b38f322fd25d9b8d63288cbe4da7a6837c1e87fc602"
  },
  "i18n": {
    "de": {
      "title": "Zsh Command Center ausrollen",
      "description": "# Zsh Command Center ausrollen\n\nZsh Command Center ausrollen\n\nAufruf: `bin/control zsh [Optionen]`.\n\nVorhandene Kurzformen: `zsh-deploy`.\n\nFeature: zsh. Die aktuelle Aktivierung prueft weiterhin Control.\n\nVoraussetzungen laut Registry:\n- `lib/control/helpers.sh`\n- `playbooks/zsh.yml`\n\n## Parameter und maschinenlesbarer Vertrag\n\nDie Angaben stammen aus den aufgefuehrten Quellen. Fehlende Erklaerungen sind\nals solche markiert. Defaults sind Hinweise und werden nicht automatisch gesetzt.\nVertrauliche Werte werden nicht dokumentiert.\n\nMit `bin/control zsh --limit HOST --check` lässt sich ein Deployment vorab prüfen. Ist `.oh-my-zsh` vorhanden, wird der Installer übersprungen. Neuinstallationen verwenden den per Commit festgelegten und mit SHA-256 geprüften Installer. Powerlevel10k verwendet einen festen Commit. Explizite TLS-Ausnahmen erzeugen eine Warnung. [Zsh-Variablen und Versionspflege](../playbooks/playbooks__zsh.md#parameter-und-maschinenlesbarer-vertrag)\n\n## Quellen und Pflege\n\n- `bin/control.d/zsh.json`\n- `bin/control.d/zsh.sh`\n- `lib/control/helpers.sh`\n\nDiese Datei ist die Pflegequelle fuer Mensch und Add-on. Bei Codeaenderungen\nBeschreibung und Quellhashs gemeinsam pruefen. Die Datenbank ist nur Cache.",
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
      "title": "Deploy Zsh Command Center",
      "description": "# Deploy Zsh Command Center\n\nDeploy Zsh Command Center\n\nRun: `bin/control zsh [options]`.\n\nAliases: `zsh-deploy`.\n\nFeature: zsh. Control checks availability at runtime.\n\nRegistry prerequisites:\n- `lib/control/helpers.sh`\n- `playbooks/zsh.yml`\n\n## Parameters\n\nThe listed sources define these parameters. Missing documentation is indicated. Defaults are informational. Credentials are omitted.\n\nUse `bin/control zsh --limit HOST --check` to preview a deployment. An existing `.oh-my-zsh` path skips the installer. Fresh installations use the commit-pinned installer after SHA-256 verification. Powerlevel10k uses a pinned commit, and explicit TLS opt-outs produce a warning. [Zsh variables and pin updates](../playbooks/playbooks__zsh.md#parameters)\n\n## Sources and maintenance\n\n- `bin/control.d/zsh.json`\n- `bin/control.d/zsh.sh`\n- `lib/control/helpers.sh`\n\nMaintain this description and its source hashes together when the code changes. The database stores a cache.",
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
