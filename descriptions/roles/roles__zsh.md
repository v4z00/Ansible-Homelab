# Role zsh

Role: `roles/zsh`.

Task names as written in the role:

- Zsh-Pakete installieren
- Vorhandene Oh-My-Zsh-Installation prüfen
- Oh My Zsh unbeaufsichtigt installieren
- Powerlevel10k bereitstellen
- Zsh-Konfiguration ausrollen
- Powerlevel10k-Konfiguration ausrollen
- Zsh als Standard-Shell setzen

The parameters list public role defaults. Internal facts, registered values and private host credentials are not form inputs.

## Parameters

The listed sources define these parameters. Missing documentation is indicated. Defaults are informational. Credentials are omitted.

`zsh_oh_my_zsh_commit` and `zsh_oh_my_zsh_installer_sha256` pin and verify the installer. `zsh_powerlevel10k_version` pins the theme checkout. [Zsh variables and pin updates](../playbooks/playbooks__zsh.md#parameters)

## Sources and maintenance

- `roles/zsh/tasks/main.yml`
- `roles/zsh/defaults/main.yml`

Maintain this description and its source hashes together when the code changes. The database stores a cache.

## Per-task TLS certificate validation (1.1.0)

In `group_vars/all/settings.yml`, `tls_validate_certs.zsh_installer_download` controls the Oh My Zsh download and `tls_validate_certs.zsh_theme_clone` the Powerlevel10k clone. Both inherit `tls_validate_certs_default` (default true). A YAML boolean `false` disables the respective check and produces a warning.

The site default is `tls_validate_certs_default`, normally true. Telegram tasks independently default to true unless their own override is set.

<details>
<summary>Deutsch</summary>

# Rolle zsh

Rolle: `roles/zsh`.

Im Bestand definierte Aufgaben:

- Zsh-Pakete installieren
- Vorhandene Oh-My-Zsh-Installation prüfen
- Oh My Zsh unbeaufsichtigt installieren
- Powerlevel10k bereitstellen
- Zsh-Konfiguration ausrollen
- Powerlevel10k-Konfiguration ausrollen
- Zsh als Standard-Shell setzen

Die Parameterliste beschreibt vorhandene oeffentliche Defaults. Task-interne Fakten, Registerwerte und Hostsecrets werden nicht in Eingabeparameter umgedeutet.


## Parameter und maschinenlesbarer Vertrag

Die Angaben stammen aus den aufgefuehrten Quellen. Fehlende Erklaerungen sind
als solche markiert. Defaults sind Hinweise und werden nicht automatisch gesetzt.
Vertrauliche Werte werden nicht dokumentiert.

`zsh_oh_my_zsh_commit` und `zsh_oh_my_zsh_installer_sha256` legen den Installer fest und sichern seine Integrität. `zsh_powerlevel10k_version` legt den Theme-Stand fest. [Zsh-Variablen und Versionspflege](../playbooks/playbooks__zsh.md#parameter-und-maschinenlesbarer-vertrag)

## Quellen und Pflege

- `roles/zsh/tasks/main.yml`
- `roles/zsh/defaults/main.yml`

Diese Datei ist die Pflegequelle fuer Mensch und Add-on. Bei Codeaenderungen
Beschreibung und Quellhashs gemeinsam pruefen. Die Datenbank ist nur Cache.


## TLS-Zertifikatspruefung pro Aufgabe (1.1.0)

Optionale Eintraege unter `tls_validate_certs` in `group_vars/all/settings.yml`.
Fehlende Einträge erben `tls_validate_certs_default` mit Standardwert `true`. Ein YAML-Boolean `false` deaktiviert die jeweilige Prüfung und erzeugt eine Warnung.
- `tls_validate_certs.zsh_installer_download`: Oh My Zsh laden (Standard true).
- `tls_validate_certs.zsh_theme_clone`: Powerlevel10k klonen (Standard true).

Standortstandard: tls_validate_certs_default (ohne Eintrag true). Telegram-Aufgaben
verwenden unabhaengig davon true als Default, ausser bei explizitem Task-Override.

</details>

<details>
<summary>Catalog metadata (JSON)</summary>

```json
{
  "schema_version": 1,
  "kind": "role",
  "ref": "roles/zsh",
  "title": "Rolle zsh",
  "documented": false,
  "fields": [
    {
      "id": "zsh_target_user",
      "label": "zsh_target_user",
      "description": "Rollen-Default; Bedeutung ueber die aufgefuehrten Tasks pruefen. Keine eigene Feldbeschreibung im Bestand.",
      "type": "string",
      "required": false,
      "sensitive": false,
      "default": "root"
    },
    {
      "id": "zsh_target_home",
      "label": "zsh_target_home",
      "description": "Rollen-Default; Bedeutung ueber die aufgefuehrten Tasks pruefen. Keine eigene Feldbeschreibung im Bestand.",
      "type": "string",
      "required": false,
      "sensitive": false,
      "default": "/root"
    },
    {
      "id": "zsh_oh_my_zsh_commit",
      "label": "zsh_oh_my_zsh_commit",
      "description": "Vollständige Commit-SHA des Installers.",
      "type": "string",
      "required": false,
      "sensitive": false,
      "default": "bb9193fa45531ff70a9beb969ddca40d5f3c8cb3"
    },
    {
      "id": "zsh_oh_my_zsh_installer_sha256",
      "label": "zsh_oh_my_zsh_installer_sha256",
      "description": "SHA-256 von tools/install.sh im festgelegten Commit.",
      "type": "string",
      "required": false,
      "sensitive": false,
      "default": "3f9f1b6269deddc51cdcab2a689f54821e6e62c24401f970de4bfafad328b2ef"
    },
    {
      "id": "zsh_oh_my_zsh_install_url",
      "label": "zsh_oh_my_zsh_install_url",
      "description": "Installer-URL mit der festgelegten Commit-SHA als Pfadsegment.",
      "type": "string",
      "required": false,
      "sensitive": false,
      "default": "https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/{{ zsh_oh_my_zsh_commit }}/tools/install.sh"
    },
    {
      "id": "zsh_powerlevel10k_repo",
      "label": "zsh_powerlevel10k_repo",
      "description": "Rollen-Default; Bedeutung ueber die aufgefuehrten Tasks pruefen. Keine eigene Feldbeschreibung im Bestand.",
      "type": "string",
      "required": false,
      "sensitive": false,
      "default": "https://github.com/romkatv/powerlevel10k.git"
    },
    {
      "id": "zsh_powerlevel10k_version",
      "label": "zsh_powerlevel10k_version",
      "description": "Vollständige Commit-SHA des Themes. Ein leerer String deaktiviert Updates.",
      "type": "string",
      "required": false,
      "sensitive": false,
      "default": "50a35cc8d9f1488d18fb8aea6cddcfc31189cc9f"
    }
  ],
  "constraints": [],
  "sources": [
    "roles/zsh/tasks/main.yml",
    "roles/zsh/defaults/main.yml"
  ],
  "source_hashes": {
    "roles/zsh/defaults/main.yml": "ad8a428d3ee1786ca968cb9cf58b6b9eb1540d465527b182bd7484baaf9ccce8",
    "roles/zsh/tasks/main.yml": "223d39f05493b9f4772c5774438b36668163b510cac43fd3fc76ce335fd3cc4a"
  },
  "i18n": {
    "de": {
      "title": "Rolle zsh",
      "description": "# Rolle zsh\n\nRolle: `roles/zsh`.\n\nIm Bestand definierte Aufgaben:\n\n- Zsh-Pakete installieren\n- Vorhandene Oh-My-Zsh-Installation prüfen\n- Oh My Zsh unbeaufsichtigt installieren\n- Powerlevel10k bereitstellen\n- Zsh-Konfiguration ausrollen\n- Powerlevel10k-Konfiguration ausrollen\n- Zsh als Standard-Shell setzen\n\nDie Parameterliste beschreibt vorhandene oeffentliche Defaults. Task-interne Fakten, Registerwerte und Hostsecrets werden nicht in Eingabeparameter umgedeutet.\n\n\n## Parameter und maschinenlesbarer Vertrag\n\nDie Angaben stammen aus den aufgefuehrten Quellen. Fehlende Erklaerungen sind\nals solche markiert. Defaults sind Hinweise und werden nicht automatisch gesetzt.\nVertrauliche Werte werden nicht dokumentiert.\n\n`zsh_oh_my_zsh_commit` und `zsh_oh_my_zsh_installer_sha256` legen den Installer fest und sichern seine Integrität. `zsh_powerlevel10k_version` legt den Theme-Stand fest. [Zsh-Variablen und Versionspflege](../playbooks/playbooks__zsh.md#parameter-und-maschinenlesbarer-vertrag)\n\n## Quellen und Pflege\n\n- `roles/zsh/tasks/main.yml`\n- `roles/zsh/defaults/main.yml`\n\nDiese Datei ist die Pflegequelle fuer Mensch und Add-on. Bei Codeaenderungen\nBeschreibung und Quellhashs gemeinsam pruefen. Die Datenbank ist nur Cache.\n\n\n## TLS-Zertifikatspruefung pro Aufgabe (1.1.0)\n\nOptionale Eintraege unter `tls_validate_certs` in `group_vars/all/settings.yml`.\nFehlende Einträge erben `tls_validate_certs_default` mit Standardwert `true`. Ein YAML-Boolean `false` deaktiviert die jeweilige Prüfung und erzeugt eine Warnung.\n- `tls_validate_certs.zsh_installer_download`: Oh My Zsh laden (Standard true).\n- `tls_validate_certs.zsh_theme_clone`: Powerlevel10k klonen (Standard true).\n\nStandortstandard: tls_validate_certs_default (ohne Eintrag true). Telegram-Aufgaben\nverwenden unabhaengig davon true als Default, ausser bei explizitem Task-Override.",
      "fields": {
        "zsh_target_user": {
          "label": "zsh_target_user",
          "description": "Rollen-Default; Bedeutung ueber die aufgefuehrten Tasks pruefen. Keine eigene Feldbeschreibung im Bestand."
        },
        "zsh_target_home": {
          "label": "zsh_target_home",
          "description": "Rollen-Default; Bedeutung ueber die aufgefuehrten Tasks pruefen. Keine eigene Feldbeschreibung im Bestand."
        },
        "zsh_oh_my_zsh_commit": {
          "label": "zsh_oh_my_zsh_commit",
          "description": "Vollständige Commit-SHA des Installers."
        },
        "zsh_oh_my_zsh_installer_sha256": {
          "label": "zsh_oh_my_zsh_installer_sha256",
          "description": "SHA-256 von tools/install.sh im festgelegten Commit."
        },
        "zsh_oh_my_zsh_install_url": {
          "label": "zsh_oh_my_zsh_install_url",
          "description": "Installer-URL mit der festgelegten Commit-SHA als Pfadsegment."
        },
        "zsh_powerlevel10k_repo": {
          "label": "zsh_powerlevel10k_repo",
          "description": "Rollen-Default; Bedeutung ueber die aufgefuehrten Tasks pruefen. Keine eigene Feldbeschreibung im Bestand."
        },
        "zsh_powerlevel10k_version": {
          "label": "zsh_powerlevel10k_version",
          "description": "Vollständige Commit-SHA des Themes. Ein leerer String deaktiviert Updates."
        }
      }
    },
    "en": {
      "title": "Role zsh",
      "description": "# Role zsh\n\nRole: `roles/zsh`.\n\nTask names as written in the role:\n\n- Zsh-Pakete installieren\n- Vorhandene Oh-My-Zsh-Installation prüfen\n- Oh My Zsh unbeaufsichtigt installieren\n- Powerlevel10k bereitstellen\n- Zsh-Konfiguration ausrollen\n- Powerlevel10k-Konfiguration ausrollen\n- Zsh als Standard-Shell setzen\n\nThe parameters list public role defaults. Internal facts, registered values and private host credentials are not form inputs.\n\n## Parameters\n\nThe listed sources define these parameters. Missing documentation is indicated. Defaults are informational. Credentials are omitted.\n\n`zsh_oh_my_zsh_commit` and `zsh_oh_my_zsh_installer_sha256` pin and verify the installer. `zsh_powerlevel10k_version` pins the theme checkout. [Zsh variables and pin updates](../playbooks/playbooks__zsh.md#parameters)\n\n## Sources and maintenance\n\n- `roles/zsh/tasks/main.yml`\n- `roles/zsh/defaults/main.yml`\n\nMaintain this description and its source hashes together when the code changes. The database stores a cache.\n\n## Per-task TLS certificate validation (1.1.0)\n\nIn `group_vars/all/settings.yml`, `tls_validate_certs.zsh_installer_download` controls the Oh My Zsh download and `tls_validate_certs.zsh_theme_clone` the Powerlevel10k clone. Both inherit `tls_validate_certs_default` (default true). A YAML boolean `false` disables the respective check and produces a warning.\n\nThe site default is `tls_validate_certs_default`, normally true. Telegram tasks independently default to true unless their own override is set.",
      "fields": {
        "zsh_target_user": {
          "label": "zsh_target_user",
          "description": "Role default. Consult the listed tasks for its purpose. The original role has no separate field description."
        },
        "zsh_target_home": {
          "label": "zsh_target_home",
          "description": "Role default. Consult the listed tasks for its purpose. The original role has no separate field description."
        },
        "zsh_oh_my_zsh_commit": {
          "label": "zsh_oh_my_zsh_commit",
          "description": "Full commit SHA of the installer."
        },
        "zsh_oh_my_zsh_installer_sha256": {
          "label": "zsh_oh_my_zsh_installer_sha256",
          "description": "SHA-256 of tools/install.sh at the pinned commit."
        },
        "zsh_oh_my_zsh_install_url": {
          "label": "zsh_oh_my_zsh_install_url",
          "description": "Installer URL with the pinned commit SHA as a path segment."
        },
        "zsh_powerlevel10k_repo": {
          "label": "zsh_powerlevel10k_repo",
          "description": "Role default. Consult the listed tasks for its purpose. The original role has no separate field description."
        },
        "zsh_powerlevel10k_version": {
          "label": "zsh_powerlevel10k_version",
          "description": "Full commit SHA of the theme. An empty string disables updates."
        }
      }
    }
  }
}
```

</details>
