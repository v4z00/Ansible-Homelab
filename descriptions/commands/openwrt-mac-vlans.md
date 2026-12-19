# Reconcile wireless MAC rules and reload after changes

Run: `bin/control openwrt-mac-vlans [options]`.

Aliases: `openwrt-mac-vlans`.

Feature: `openwrt_mac_vlans`.

Registry prerequisites:
- `lib/control/helpers.sh`
- `playbooks/network/openwrt/configure_mac_vlans.yml`
- `roles/openwrt_mac_vlans/tasks/main.yml`

## Adopt existing wireless rules

For existing managed wireless sections, set `openwrt_managed_prefix` to the prefix already in use. New installations use `ansible_vlan`.

## Parameters

## Sources and maintenance

- `bin/control.d/openwrt-mac-vlans.json`
- `bin/control.d/openwrt-mac-vlans.sh`
- `lib/control/helpers.sh`

<details>
<summary>Deutsch</summary>

# WLAN-MAC-Sollzustand abgleichen und bei Aenderung automatisch neu laden

Aufruf: `bin/control openwrt-mac-vlans [Optionen]`.

Vorhandene Kurzformen: `openwrt-mac-vlans`.

Der Befehl gehört zum Feature `openwrt_mac_vlans`.

Voraussetzungen laut Registry:
- `lib/control/helpers.sh`
- `playbooks/network/openwrt/configure_mac_vlans.yml`
- `roles/openwrt_mac_vlans/tasks/main.yml`

## Bestehende WLAN-Regeln übernehmen

Für bereits verwaltete WLAN-Abschnitte setzt du `openwrt_managed_prefix` auf das bisher verwendete Präfix. Neue Installationen verwenden `ansible_vlan`.

## Parameter für die TUI

## Quellen und Pflege

- `bin/control.d/openwrt-mac-vlans.json`
- `bin/control.d/openwrt-mac-vlans.sh`
- `lib/control/helpers.sh`

</details>

<details>
<summary>Catalog metadata (JSON)</summary>

```json
{
  "schema_version": 1,
  "kind": "command",
  "ref": "openwrt-mac-vlans",
  "title": "WLAN-MAC-Sollzustand abgleichen und bei Aenderung automatisch neu laden",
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
    "bin/control.d/openwrt-mac-vlans.json",
    "bin/control.d/openwrt-mac-vlans.sh",
    "lib/control/helpers.sh"
  ],
  "source_hashes": {
    "bin/control.d/openwrt-mac-vlans.json": "7ff2498c4aee6238b318587575adca7625466a70b1d44d0f254e14c701d53e37",
    "bin/control.d/openwrt-mac-vlans.sh": "174f55ae1cfcd7d0d08c538baf4bfe6100ac374e9e0529b88d9038079c6e9e65",
    "lib/control/helpers.sh": "0c677af37e107d991059f976f9991a1b0bfd36f9543c7932a194f13ae8964049"
  },
  "i18n": {
    "de": {
      "title": "WLAN-MAC-Sollzustand abgleichen und bei Aenderung automatisch neu laden",
      "description": "# WLAN-MAC-Sollzustand abgleichen und bei Aenderung automatisch neu laden\n\nAufruf: `bin/control openwrt-mac-vlans [Optionen]`.\n\nVorhandene Kurzformen: `openwrt-mac-vlans`.\n\nDer Befehl gehört zum Feature `openwrt_mac_vlans`.\n\nVoraussetzungen laut Registry:\n- `lib/control/helpers.sh`\n- `playbooks/network/openwrt/configure_mac_vlans.yml`\n- `roles/openwrt_mac_vlans/tasks/main.yml`\n\n## Bestehende WLAN-Regeln übernehmen\n\nFür bereits verwaltete WLAN-Abschnitte setzt du `openwrt_managed_prefix` auf das bisher verwendete Präfix. Neue Installationen verwenden `ansible_vlan`.\n\n## Parameter für die TUI\n\n## Quellen und Pflege\n\n- `bin/control.d/openwrt-mac-vlans.json`\n- `bin/control.d/openwrt-mac-vlans.sh`\n- `lib/control/helpers.sh`",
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
      "title": "Reconcile wireless MAC rules and reload after changes",
      "description": "# Reconcile wireless MAC rules and reload after changes\n\nRun: `bin/control openwrt-mac-vlans [options]`.\n\nAliases: `openwrt-mac-vlans`.\n\nFeature: `openwrt_mac_vlans`.\n\nRegistry prerequisites:\n- `lib/control/helpers.sh`\n- `playbooks/network/openwrt/configure_mac_vlans.yml`\n- `roles/openwrt_mac_vlans/tasks/main.yml`\n\n## Adopt existing wireless rules\n\nFor existing managed wireless sections, set `openwrt_managed_prefix` to the prefix already in use. New installations use `ansible_vlan`.\n\n## Parameters\n\n## Sources and maintenance\n\n- `bin/control.d/openwrt-mac-vlans.json`\n- `bin/control.d/openwrt-mac-vlans.sh`\n- `lib/control/helpers.sh`",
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
