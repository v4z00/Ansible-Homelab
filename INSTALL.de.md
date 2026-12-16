🇬🇧 [English](INSTALL.md) | 🇩🇪 [Deutsch](INSTALL.de.md)

# Ansible-Homelab installieren

[Zurück zur README](README.de.md)

## Inhaltsverzeichnis

- [Voraussetzungen](#voraussetzungen)
- [Signierte Installation](#signierte-installation)
- [Lokaler Checkout](#lokaler-checkout)
- [Update, Prüfung und Rückweg](#update-prüfung-und-rückweg)
- [Fehlerdiagnose und Betrieb](#fehlerdiagnose-und-betrieb)

## Voraussetzungen

Homelab ist ein Allgm-Overlay und kein eigenständiger Controller. Die [Allgm-Installationsanleitung](https://github.com/v4z00/Ansible-Allgm/blob/main/INSTALL.de.md) befolgen: Debian 12 oder 13 vorbereiten, Administrator- und Netzwerkzugang sicherstellen sowie vertrauenswürdigen Bootstrap und Release-Schlüssel je Modul unabhängig bereitstellen. Siehe [Einrichtung signierter Releases](https://github.com/v4z00/Ansible-Allgm/blob/main/descriptions/configurations/signed-releases.md). Der Bootstrap prüft SSH-signierte Releases und SHA-256-Manifeste; ein gemeinsam mit nicht vertrauenswürdigem Code heruntergeladener Hash ist kein unabhängiger Vertrauensanker.

Die öffentliche Release-Quelle braucht kein Token. Benötigt ein separates privates Add-on eines, ein kurzlebiges Fine-grained-Token nur für dessen Repository mit Contents: Read-only verwenden. Keine Token in URLs, Argumenten, Shell-Historie, Git-Konfiguration oder Logs ablegen. Die unterstützte Option `--addon-token-file NAME=PFAD` liest zwingend ein Token aus einer Datei: Datei gemäß eigener Richtlinie schützen und entfernen. `--addon-url NAME=HTTPS_URL` wählt eine Add-on-Quelle. Private URLs und Zugangsdaten nicht in Berichte übernehmen.

## Signierte Installation

Nach Einrichtung der Vertrauensbasis auf dem vorgesehenen Controller ausführen:

```sh
sudo /usr/bin/python3 -I -B /usr/local/lib/ansible-controller/tools/release_bootstrap.py --profile Homelab --lang de
```

Alternativ ruft `install.sh --lang de` dieses Repositorys den bereits eingerichteten Bootstrap selbst mit `--profile Homelab` auf. Fehlt der Bootstrap, bricht das Skript ab; allein stellt es keine Vertrauensbasis her. Der Bootstrap akzeptiert außerdem signierte Offline-Git-Bundles mit `--bundle NAME=PFAD` je bereitgestelltem Modul und erstellt frische Checkouts aus geprüften Commits. Bundle- und Release-Details stehen in der [bestehenden Installations- und Migrationsanleitung](descriptions/configurations/installation-homelab.md) und bei Allgm.

## Lokaler Checkout

`install-controller` sucht einen benachbarten Checkout `Ansible-Allgm` oder ersatzweise `Allgm`. `--allgm PFAD` muss an erster Stelle stehen und wählt einen anderen Allgm-Checkout; die übrigen Argumente gehen an dessen `bin/install-controller`. Es setzt `ANSIBLE_STAGING_SOURCE` auf diesen Checkout und `ANSIBLE_STAGING_OVERLAY=Homelab`. Der Basisinstaller kann den Python-Interpreter über `CONTROLLER_PYTHON` wählen; zum Kopieren benötigt er Python ab 3.10, für Ansible Python 3.11–3.13.

Eine lokale Checkout-Installation ist keinem geprüften signierten Release gleichzusetzen. Quelle und lokales Allgm-Verfahren vor Einsatz von `--unverified-local-checkout` prüfen; eine fehlgeschlagene Signaturprüfung niemals damit umgehen. Eine Erstinstallation kann fehlende Debian-Pakete installieren und ins Ziel schreiben. Optionen und Zielbehandlung stehen in der [Allgm-Installationsanleitung](https://github.com/v4z00/Ansible-Allgm/blob/main/INSTALL.de.md).

## Update, Prüfung und Rückweg

Vor Übernahme oder Update Controller sichern und Wiederherstellung testen. Alle bereits registrierten Module mitgeben. Zuerst Vorschau ausführen:

```sh
sudo /usr/bin/python3 -I -B /usr/local/lib/ansible-controller/tools/release_bootstrap.py --profile Homelab --update
```

Plan prüfen und Konflikte lösen. Erst nach Freigabe den exakten Plan-Hash mit `--apply PLAN_SHA256` zusammen mit `--update` übergeben; das Anwenden schreibt Änderungen. Den Platzhalter nicht als echten Hash eingeben.

```sh
cd /root/ansible
bin/control module-versions
bin/control list
bin/control update-check --remote
```

Installierte Module stehen in `versions.txt`; Modulversionen, Anwendungsversionen und signierte Release-Tags sind zu unterscheiden. Der Installer meldet eine Sicherungskennung. `bin/control update-check --rollback BACKUP_ID` stellt vorherigen Controller-Code wieder her und ist **schreibend**; Änderungen auf verwalteten Hosts werden nicht zurückgenommen. Danach Konfiguration und Funktion prüfen. Siehe [Freigabe und Archivierung](https://github.com/v4z00/Ansible-Allgm/blob/main/descriptions/commands/update-check.md).

## Fehlerdiagnose und Betrieb

- Bootstrap fehlt: Vertrauensbasis nach Allgm-Anleitung bereitstellen; erst nach Schlüsselprüfung erneut ausführen.
- Allgm-Checkout oder ausführbarer Installer fehlt: gültigen Checkout mit `--allgm PFAD` angeben; diesen Weg nicht mit signierter Installation verwechseln.
- Signatur-, Hash- oder Plankonflikt: stoppen, Quelle und Plan prüfen und Abweichung beheben statt Prüfungen abzuschalten.
- Rechte oder Verbindung fehlen: Voraussetzungen, vorgesehene Ziele und Rechteausweitung ohne Offenlegung von Geheimnissen prüfen.
- Eigenes Inventar, Zugangsdaten und Sicherungsziele getrennt von `examples/` pflegen. Auswirkungen und Wiederherstellung vorher prüfen; Netzwerkpflege kann den Zugang unterbrechen, Speicher- und Sicherungsarbeiten können Daten ändern.

Eigene Abläufe als separates lokales Paket mit `code/playbooks/`, `code/roles/` oder `code/scripts/` pflegen; die bestehende Anleitung erklärt Installation und lokale Integritätsprüfungen. Nur bei Mitarbeit Repository-Hooks mit `git config core.hooksPath .githooks` aktivieren; Commits aktualisieren das SHA-256-Manifest.
