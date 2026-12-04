# Playbook playbooks/zsh.yml

Playbook: `playbooks/zsh.yml`.

Play and task names as written in the playbook:

- Zsh Command Center ausrollen

Run the corresponding Control command. Roles, inventory and site settings also affect this playbook. Check support for --limit and check mode before use.

## Parameters

The listed sources define these parameters. Missing documentation is indicated. Defaults are informational. Credentials are omitted.

| Variable | Purpose |
| --- | --- |
| `zsh_oh_my_zsh_commit` | Full commit SHA for the Oh My Zsh installer URL. |
| `zsh_oh_my_zsh_installer_sha256` | SHA-256 of `tools/install.sh` at that commit, as 64 lowercase hex characters. |
| `zsh_oh_my_zsh_install_url` | Optional custom URL with the same commit as a path segment. |
| `zsh_powerlevel10k_version` | Full Powerlevel10k commit SHA. An empty string allows a first clone at the repository's default revision and disables updates. |

`tls_validate_certs.zsh_installer_download` and `tls_validate_certs.zsh_theme_clone` inherit `tls_validate_certs_default`, which defaults to `true`. A YAML boolean `false` disables the respective check and produces a warning when the task runs. The installer checksum is always verified before execution.

An existing `.oh-my-zsh` path skips the installer download and execution. Check mode skips the installer block. The upstream installer uses its own Git settings when cloning Oh My Zsh.

## Updating the pins

Resolve the current upstream revisions, review the revisions and the installer, and hash the installer from its commit URL.

```sh
git ls-remote https://github.com/ohmyzsh/ohmyzsh.git HEAD
git ls-remote https://github.com/romkatv/powerlevel10k.git HEAD
installer=$(mktemp)
curl -fsSL "https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/COMMIT/tools/install.sh" -o "$installer" &&
  sha256sum "$installer"
less "$installer"
rm -- "$installer"
```

Replace `COMMIT` with the selected Oh My Zsh SHA. Update the three pins together in `roles/zsh/defaults/main.yml`.

## Sources and maintenance

- `playbooks/zsh.yml`
- `roles/zsh/tasks/main.yml`
- `roles/zsh/defaults/main.yml`

Maintain this description and its source hashes together when the code changes. The database stores a cache.

<details>
<summary>Deutsch</summary>

# Playbook playbooks/zsh.yml

Vorhandener Einstieg: `playbooks/zsh.yml`.

Im Quelltext benannte Plays/Aufgaben:

- Zsh Command Center ausrollen

Ausfuehrung bevorzugt ueber den passenden Control-Befehl. Die Datei allein beschreibt nicht alle effektiven Variablen: Rollen, Inventar und lokale Standortkonfiguration wirken weiterhin. Keine allgemeinen --check-/Limit-Garantien daraus ableiten.


## Parameter und maschinenlesbarer Vertrag

Die Angaben stammen aus den aufgefuehrten Quellen. Fehlende Erklaerungen sind
als solche markiert. Defaults sind Hinweise und werden nicht automatisch gesetzt.
Vertrauliche Werte werden nicht dokumentiert.

| Variable | Zweck |
| --- | --- |
| `zsh_oh_my_zsh_commit` | Vollständige Commit-SHA für die URL des Oh-My-Zsh-Installers. |
| `zsh_oh_my_zsh_installer_sha256` | SHA-256 von `tools/install.sh` in diesem Commit als 64 kleingeschriebene Hex-Zeichen. |
| `zsh_oh_my_zsh_install_url` | Optionale eigene URL mit demselben Commit als Pfadsegment. |
| `zsh_powerlevel10k_version` | Vollständige Powerlevel10k-Commit-SHA. Ein leerer String erlaubt den ersten Clone vom Standardstand des Repos und deaktiviert Updates. |

`tls_validate_certs.zsh_installer_download` und `tls_validate_certs.zsh_theme_clone` erben `tls_validate_certs_default` mit Standardwert `true`. Ein YAML-Boolean `false` deaktiviert die jeweilige Prüfung und erzeugt beim Ausführen der Aufgabe eine Warnung. Vor der Ausführung wird die Prüfsumme des Installers immer geprüft.

Bei vorhandenem `.oh-my-zsh`-Pfad entfallen Download und Ausführung des Installers. Der Check-Mode überspringt den Installationsblock. Beim Klonen von Oh My Zsh verwendet der Upstream-Installer seine eigenen Git-Einstellungen.

## Festgelegte Versionen aktualisieren

Die aktuellen Upstream-Stände ermitteln, die ausgewählten Commits und den Installer prüfen und den Installer von seiner Commit-URL laden und hashen.

```sh
git ls-remote https://github.com/ohmyzsh/ohmyzsh.git HEAD
git ls-remote https://github.com/romkatv/powerlevel10k.git HEAD
installer=$(mktemp)
curl -fsSL "https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/COMMIT/tools/install.sh" -o "$installer" &&
  sha256sum "$installer"
less "$installer"
rm -- "$installer"
```

`COMMIT` durch die ausgewählte Oh-My-Zsh-SHA ersetzen. Die drei Werte gemeinsam in `roles/zsh/defaults/main.yml` aktualisieren.

## Quellen und Pflege

- `playbooks/zsh.yml`
- `roles/zsh/tasks/main.yml`
- `roles/zsh/defaults/main.yml`

Diese Datei ist die Pflegequelle fuer Mensch und Add-on. Bei Codeaenderungen
Beschreibung und Quellhashs gemeinsam pruefen. Die Datenbank ist nur Cache.

</details>

<details>
<summary>Catalog metadata (JSON)</summary>

```json
{
  "schema_version": 1,
  "kind": "playbook",
  "ref": "playbooks/zsh.yml",
  "title": "Playbook playbooks/zsh.yml",
  "documented": true,
  "fields": [],
  "constraints": [],
  "sources": [
    "playbooks/zsh.yml",
    "roles/zsh/tasks/main.yml",
    "roles/zsh/defaults/main.yml"
  ],
  "source_hashes": {
    "playbooks/zsh.yml": "9c8de8a0086afb61e8df93d67b59329632ee983cf94359f059ddf3c9c1091297",
    "roles/zsh/defaults/main.yml": "ad8a428d3ee1786ca968cb9cf58b6b9eb1540d465527b182bd7484baaf9ccce8",
    "roles/zsh/tasks/main.yml": "223d39f05493b9f4772c5774438b36668163b510cac43fd3fc76ce335fd3cc4a"
  },
  "i18n": {
    "de": {
      "title": "Playbook playbooks/zsh.yml",
      "description": "# Playbook playbooks/zsh.yml\n\nVorhandener Einstieg: `playbooks/zsh.yml`.\n\nIm Quelltext benannte Plays/Aufgaben:\n\n- Zsh Command Center ausrollen\n\nAusfuehrung bevorzugt ueber den passenden Control-Befehl. Die Datei allein beschreibt nicht alle effektiven Variablen: Rollen, Inventar und lokale Standortkonfiguration wirken weiterhin. Keine allgemeinen --check-/Limit-Garantien daraus ableiten.\n\n\n## Parameter und maschinenlesbarer Vertrag\n\nDie Angaben stammen aus den aufgefuehrten Quellen. Fehlende Erklaerungen sind\nals solche markiert. Defaults sind Hinweise und werden nicht automatisch gesetzt.\nVertrauliche Werte werden nicht dokumentiert.\n\n| Variable | Zweck |\n| --- | --- |\n| `zsh_oh_my_zsh_commit` | Vollständige Commit-SHA für die URL des Oh-My-Zsh-Installers. |\n| `zsh_oh_my_zsh_installer_sha256` | SHA-256 von `tools/install.sh` in diesem Commit als 64 kleingeschriebene Hex-Zeichen. |\n| `zsh_oh_my_zsh_install_url` | Optionale eigene URL mit demselben Commit als Pfadsegment. |\n| `zsh_powerlevel10k_version` | Vollständige Powerlevel10k-Commit-SHA. Ein leerer String erlaubt den ersten Clone vom Standardstand des Repos und deaktiviert Updates. |\n\n`tls_validate_certs.zsh_installer_download` und `tls_validate_certs.zsh_theme_clone` erben `tls_validate_certs_default` mit Standardwert `true`. Ein YAML-Boolean `false` deaktiviert die jeweilige Prüfung und erzeugt beim Ausführen der Aufgabe eine Warnung. Vor der Ausführung wird die Prüfsumme des Installers immer geprüft.\n\nBei vorhandenem `.oh-my-zsh`-Pfad entfallen Download und Ausführung des Installers. Der Check-Mode überspringt den Installationsblock. Beim Klonen von Oh My Zsh verwendet der Upstream-Installer seine eigenen Git-Einstellungen.\n\n## Festgelegte Versionen aktualisieren\n\nDie aktuellen Upstream-Stände ermitteln, die ausgewählten Commits und den Installer prüfen und den Installer von seiner Commit-URL laden und hashen.\n\n```sh\ngit ls-remote https://github.com/ohmyzsh/ohmyzsh.git HEAD\ngit ls-remote https://github.com/romkatv/powerlevel10k.git HEAD\ninstaller=$(mktemp)\ncurl -fsSL \"https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/COMMIT/tools/install.sh\" -o \"$installer\" &&\n  sha256sum \"$installer\"\nless \"$installer\"\nrm -- \"$installer\"\n```\n\n`COMMIT` durch die ausgewählte Oh-My-Zsh-SHA ersetzen. Die drei Werte gemeinsam in `roles/zsh/defaults/main.yml` aktualisieren.\n\n## Quellen und Pflege\n\n- `playbooks/zsh.yml`\n- `roles/zsh/tasks/main.yml`\n- `roles/zsh/defaults/main.yml`\n\nDiese Datei ist die Pflegequelle fuer Mensch und Add-on. Bei Codeaenderungen\nBeschreibung und Quellhashs gemeinsam pruefen. Die Datenbank ist nur Cache.",
      "fields": {}
    },
    "en": {
      "title": "Playbook playbooks/zsh.yml",
      "description": "# Playbook playbooks/zsh.yml\n\nPlaybook: `playbooks/zsh.yml`.\n\nPlay and task names as written in the playbook:\n\n- Zsh Command Center ausrollen\n\nRun the corresponding Control command. Roles, inventory and site settings also affect this playbook. Check support for --limit and check mode before use.\n\n## Parameters\n\nThe listed sources define these parameters. Missing documentation is indicated. Defaults are informational. Credentials are omitted.\n\n| Variable | Purpose |\n| --- | --- |\n| `zsh_oh_my_zsh_commit` | Full commit SHA for the Oh My Zsh installer URL. |\n| `zsh_oh_my_zsh_installer_sha256` | SHA-256 of `tools/install.sh` at that commit, as 64 lowercase hex characters. |\n| `zsh_oh_my_zsh_install_url` | Optional custom URL with the same commit as a path segment. |\n| `zsh_powerlevel10k_version` | Full Powerlevel10k commit SHA. An empty string allows a first clone at the repository's default revision and disables updates. |\n\n`tls_validate_certs.zsh_installer_download` and `tls_validate_certs.zsh_theme_clone` inherit `tls_validate_certs_default`, which defaults to `true`. A YAML boolean `false` disables the respective check and produces a warning when the task runs. The installer checksum is always verified before execution.\n\nAn existing `.oh-my-zsh` path skips the installer download and execution. Check mode skips the installer block. The upstream installer uses its own Git settings when cloning Oh My Zsh.\n\n## Updating the pins\n\nResolve the current upstream revisions, review the revisions and the installer, and hash the installer from its commit URL.\n\n```sh\ngit ls-remote https://github.com/ohmyzsh/ohmyzsh.git HEAD\ngit ls-remote https://github.com/romkatv/powerlevel10k.git HEAD\ninstaller=$(mktemp)\ncurl -fsSL \"https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/COMMIT/tools/install.sh\" -o \"$installer\" &&\n  sha256sum \"$installer\"\nless \"$installer\"\nrm -- \"$installer\"\n```\n\nReplace `COMMIT` with the selected Oh My Zsh SHA. Update the three pins together in `roles/zsh/defaults/main.yml`.\n\n## Sources and maintenance\n\n- `playbooks/zsh.yml`\n- `roles/zsh/tasks/main.yml`\n- `roles/zsh/defaults/main.yml`\n\nMaintain this description and its source hashes together when the code changes. The database stores a cache.",
      "fields": {}
    }
  }
}
```

</details>
