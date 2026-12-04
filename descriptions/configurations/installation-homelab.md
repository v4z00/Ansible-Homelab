# Install Ansible-Homelab on Debian

## Quick install

Provision the trusted bootstrap and per-module release keys on Debian 12 or 13. The bootstrap verifies the SSH-signed releases and then checks their SHA-256 manifests. It records the installed modules in `versions.txt`. [Provisioning and signed releases](https://github.com/v4z00/Ansible-Allgm/blob/main/descriptions/configurations/signed-releases.md)

```sh
sudo /usr/bin/python3 -I -B /usr/local/lib/ansible-controller/tools/release_bootstrap.py --profile Homelab --lang en
```

## Install from a checkout

Provide a verified source as a Git bundle containing the signed tag, using `--bundle NAME=PATH` for each supplied module. The provisioned bootstrap creates its own checkout of the verified commit before running the installer.

## Adopt an existing controller

Review the preview and use its exact plan hash. Provide all previously registered modules when running the bootstrap.

```sh
sudo /usr/bin/python3 -I -B /usr/local/lib/ansible-controller/tools/release_bootstrap.py --profile Homelab --update
sudo /usr/bin/python3 -I -B /usr/local/lib/ansible-controller/tools/release_bootstrap.py --profile Homelab --update --apply PLAN_SHA256
/root/ansible/bin/control update-check --remote
```

The installer preserves inventory, site variables and local files and reports a rollback ID. Use `/root/ansible/bin/control update-check --rollback BACKUP_ID` to restore the previous controller code.

## Local extensions

`install.sh` installs this profile and the shared base. Entry points for OpenWrt, storage and backups are under `playbooks/`, with their tasks in `roles/`. Command usage and prerequisites are under `descriptions/`.

Maintain custom workflows in a separate local package with `code/playbooks/`, `code/roles/` or `code/scripts/`. After installing the profile, install the package as root and verify its local SHA-256 hashes:

```bash
cd /root/ansible
python3 tools/local_extension.py install /root/mein-paket
bin/control update-check --only local
```

[Approval, execution and archiving in the base project](https://github.com/v4z00/Ansible-Allgm/blob/main/descriptions/commands/update-check.md).

## Contribute

In the development checkout, enable Git hooks once with `git config core.hooksPath .githooks`. Commits refresh the SHA-256 manifest.

<details>
<summary>Deutsch</summary>

# Ansible-Homelab auf Debian installieren

## Schnellinstallation

Auf Debian 12 oder 13 zuerst den vertrauenswürdigen Bootstrap und die Schlüssel für die eingesetzten Module bereitstellen. Der Bootstrap prüft die SSH-signierten Releases und anschließend die SHA-256-Manifeste. Die installierten Module stehen in `versions.txt`. [Vertrauensbasis und signierte Releases](https://github.com/v4z00/Ansible-Allgm/blob/main/descriptions/configurations/signed-releases.md)

```sh
sudo /usr/bin/python3 -I -B /usr/local/lib/ansible-controller/tools/release_bootstrap.py --profile Homelab --lang de
```

## Installation aus einem Checkout

Eine Offline-Quelle als Git-Bundle mit signiertem Tag über `--bundle NAME=PFAD` bereitstellen. Der provisionierte Bootstrap startet den Installer aus einer frisch erstellten Arbeitskopie des geprüften Commits.

## Bestehenden Controller übernehmen

Die Vorschau prüfen und ihren Plan-Hash übernehmen. Beim Bootstrap alle bereits registrierten Module mitgeben.

```sh
sudo /usr/bin/python3 -I -B /usr/local/lib/ansible-controller/tools/release_bootstrap.py --profile Homelab --update
sudo /usr/bin/python3 -I -B /usr/local/lib/ansible-controller/tools/release_bootstrap.py --profile Homelab --update --apply PLAN_SHA256
/root/ansible/bin/control update-check --remote
```

Der Installer erhält Inventory, Standortvariablen und lokale Dateien und meldet eine Sicherungskennung. Den älteren Controllercode mit `/root/ansible/bin/control update-check --rollback SICHERUNGSKENNUNG` wiederherstellen.

## Lokale Erweiterungen

`install.sh` richtet dieses Profil und die gemeinsame Basis ein. Unter `playbooks/` liegen die Einstiege für OpenWrt, Storage und Sicherungen, unter `roles/` die zugehörigen Aufgaben. `descriptions/` erläutert Befehle und Voraussetzungen.

Für einen eigenen Ablauf ein separates lokales Paket mit `code/playbooks/`, `code/roles/` oder `code/scripts/` pflegen. Nach der Profilinstallation als root das Paket installieren und die lokalen SHA-256 prüfen:

```bash
cd /root/ansible
python3 tools/local_extension.py install /root/mein-paket
bin/control update-check --only local
```

[Freigabe, Ausführung und Archivierung im Basisprojekt](https://github.com/v4z00/Ansible-Allgm/blob/main/descriptions/commands/update-check.md).

## Am Repo mitarbeiten

Aktiviere im Entwicklungs-Checkout einmalig die Git-Hooks mit `git config core.hooksPath .githooks`. Beim Commit aktualisieren sie das SHA-256-Manifest.

</details>

<details>
<summary>Catalog metadata (JSON)</summary>

```json
{
  "schema_version": 1,
  "kind": "configuration",
  "ref": "installation/homelab",
  "title": "Ansible-Homelab auf Debian installieren",
  "documented": true,
  "fields": [],
  "sources": [],
  "source_hashes": {},
  "i18n": {
    "de": {
      "title": "Ansible-Homelab auf Debian installieren",
      "description": "# Ansible-Homelab auf Debian installieren\n\n## Schnellinstallation\n\nAuf Debian 12 oder 13 zuerst den vertrauenswürdigen Bootstrap und die Schlüssel für die eingesetzten Module bereitstellen. Der Bootstrap prüft die SSH-signierten Releases und anschließend die SHA-256-Manifeste. Die installierten Module stehen in `versions.txt`. [Vertrauensbasis und signierte Releases](https://github.com/v4z00/Ansible-Allgm/blob/main/descriptions/configurations/signed-releases.md)\n\n```sh\nsudo /usr/bin/python3 -I -B /usr/local/lib/ansible-controller/tools/release_bootstrap.py --profile Homelab --lang de\n```\n\n## Installation aus einem Checkout\n\nEine Offline-Quelle als Git-Bundle mit signiertem Tag über `--bundle NAME=PFAD` bereitstellen. Der provisionierte Bootstrap startet den Installer aus einer frisch erstellten Arbeitskopie des geprüften Commits.\n\n## Bestehenden Controller übernehmen\n\nDie Vorschau prüfen und ihren Plan-Hash übernehmen. Beim Bootstrap alle bereits registrierten Module mitgeben.\n\n```sh\nsudo /usr/bin/python3 -I -B /usr/local/lib/ansible-controller/tools/release_bootstrap.py --profile Homelab --update\nsudo /usr/bin/python3 -I -B /usr/local/lib/ansible-controller/tools/release_bootstrap.py --profile Homelab --update --apply PLAN_SHA256\n/root/ansible/bin/control update-check --remote\n```\n\nDer Installer erhält Inventory, Standortvariablen und lokale Dateien und meldet eine Sicherungskennung. Den älteren Controllercode mit `/root/ansible/bin/control update-check --rollback SICHERUNGSKENNUNG` wiederherstellen.\n\n## Lokale Erweiterungen\n\n`install.sh` richtet dieses Profil und die gemeinsame Basis ein. Unter `playbooks/` liegen die Einstiege für OpenWrt, Storage und Sicherungen, unter `roles/` die zugehörigen Aufgaben. `descriptions/` erläutert Befehle und Voraussetzungen.\n\nFür einen eigenen Ablauf ein separates lokales Paket mit `code/playbooks/`, `code/roles/` oder `code/scripts/` pflegen. Nach der Profilinstallation als root das Paket installieren und die lokalen SHA-256 prüfen:\n\n```bash\ncd /root/ansible\npython3 tools/local_extension.py install /root/mein-paket\nbin/control update-check --only local\n```\n\n[Freigabe, Ausführung und Archivierung im Basisprojekt](https://github.com/v4z00/Ansible-Allgm/blob/main/descriptions/commands/update-check.md).\n\n## Am Repo mitarbeiten\n\nAktiviere im Entwicklungs-Checkout einmalig die Git-Hooks mit `git config core.hooksPath .githooks`. Beim Commit aktualisieren sie das SHA-256-Manifest.",
      "fields": {}
    },
    "en": {
      "title": "Install Ansible-Homelab on Debian",
      "description": "# Install Ansible-Homelab on Debian\n\n## Quick install\n\nProvision the trusted bootstrap and per-module release keys on Debian 12 or 13. The bootstrap verifies the SSH-signed releases and then checks their SHA-256 manifests. It records the installed modules in `versions.txt`. [Provisioning and signed releases](https://github.com/v4z00/Ansible-Allgm/blob/main/descriptions/configurations/signed-releases.md)\n\n```sh\nsudo /usr/bin/python3 -I -B /usr/local/lib/ansible-controller/tools/release_bootstrap.py --profile Homelab --lang en\n```\n\n## Install from a checkout\n\nProvide a verified source as a Git bundle containing the signed tag, using `--bundle NAME=PATH` for each supplied module. The provisioned bootstrap creates its own checkout of the verified commit before running the installer.\n\n## Adopt an existing controller\n\nReview the preview and use its exact plan hash. Provide all previously registered modules when running the bootstrap.\n\n```sh\nsudo /usr/bin/python3 -I -B /usr/local/lib/ansible-controller/tools/release_bootstrap.py --profile Homelab --update\nsudo /usr/bin/python3 -I -B /usr/local/lib/ansible-controller/tools/release_bootstrap.py --profile Homelab --update --apply PLAN_SHA256\n/root/ansible/bin/control update-check --remote\n```\n\nThe installer preserves inventory, site variables and local files and reports a rollback ID. Use `/root/ansible/bin/control update-check --rollback BACKUP_ID` to restore the previous controller code.\n\n## Local extensions\n\n`install.sh` installs this profile and the shared base. Entry points for OpenWrt, storage and backups are under `playbooks/`, with their tasks in `roles/`. Command usage and prerequisites are under `descriptions/`.\n\nMaintain custom workflows in a separate local package with `code/playbooks/`, `code/roles/` or `code/scripts/`. After installing the profile, install the package as root and verify its local SHA-256 hashes:\n\n```bash\ncd /root/ansible\npython3 tools/local_extension.py install /root/mein-paket\nbin/control update-check --only local\n```\n\n[Approval, execution and archiving in the base project](https://github.com/v4z00/Ansible-Allgm/blob/main/descriptions/commands/update-check.md).\n\n## Contribute\n\nIn the development checkout, enable Git hooks once with `git config core.hooksPath .githooks`. Commits refresh the SHA-256 manifest.",
      "fields": {}
    }
  }
}
```

</details>
