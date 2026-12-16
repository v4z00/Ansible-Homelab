🇬🇧 [English](README.md) | 🇩🇪 [Deutsch](README.de.md)

# Ansible-Homelab

[![CI (staging)](https://github.com/v4z00/Ansible-Homelab/actions/workflows/ci.yml/badge.svg?branch=staging)](https://github.com/v4z00/Ansible-Homelab/actions/workflows/ci.yml?query=branch%3Astaging)

Infrastruktur-Overlay für [Ansible-Allgm](https://github.com/v4z00/Ansible-Allgm/blob/main/README.de.md), kein eigenständiger Controller-Ersatz. Es ergänzt Sicherungen, OpenWrt- und Speicherwartung. Entwicklung und Tests erfolgen auf `staging`, stabile Releases kommen aus `main`. KI unterstützt die Entwicklung; unerwartetes Verhalten bitte mit bereinigtem Beispiel und Version melden.

## Inhaltsverzeichnis

- [Architektur](#architektur)
- [Voraussetzungen und Installation](#voraussetzungen-und-installation)
- [Nutzung und Beispiele](#nutzung-und-beispiele)
- [Updates und Fehlerdiagnose](#updates-und-fehlerdiagnose)
- [Sicherheit und Dokumentation](#sicherheit-und-dokumentation)
- [Ökosystem](#ökosystem)

## Architektur

| Verzeichnis | Zweck |
|---|---|
| `bin/` | Erweiterungen der Controller-Befehle |
| `examples/` | Beispielkonfiguration, kein Inventar für das eigene Netz |
| `playbooks/` | Einstiege für Sicherung, Netzwerk und Speicher |
| `roles/` | Aufgaben der Playbooks |
| `scripts/` | Hilfsskripte |
| `tools/` | Controller-Werkzeuge |
| `update_check/` | Profil- und Update-Metadaten |

## Voraussetzungen und Installation

Debian 12 oder 13, die Allgm-Controller-Voraussetzungen, Administratorrechte, Netzwerkzugang zu den Release-Quellen und eine unabhängig eingerichtete Release-Vertrauensbasis werden benötigt. Siehe [Installation](INSTALL.de.md) und [Allgm-Installationsanleitung](https://github.com/v4z00/Ansible-Allgm/blob/main/INSTALL.de.md). Für die öffentliche Quelle ist kein Token nötig. Eine frische Homelab-Installation bringt die Basis mit; Bootstrap und Schlüssel müssen vorher bereitgestellt werden.

Nach Einrichtung der Voraussetzungen installiert der signierte Bootstrap das Profil:

```sh
sudo /usr/bin/python3 -I -B /usr/local/lib/ansible-controller/tools/release_bootstrap.py --profile Homelab --lang de
```

Ergebnis im installierten Controller-Verzeichnis prüfen:

```sh
cd /root/ansible
bin/control module-versions
bin/control list
```

## Nutzung und Beispiele

Echtes Inventar, Standortvariablen, Zugangsdaten und Sicherungsziele getrennt von den Beispielen pflegen. Vor Aufträgen Ziele, Rechte, Wiederherstellung und Netzwerkverbindung prüfen. Sicherungs- und Speicherarbeiten können Daten ändern oder offenlegen; Router- und AP-Wartung kann den Zugang unterbrechen. APs für Neustarts in Wellen einteilen und den administrativen AP kennzeichnen, damit er zuletzt bearbeitet wird; eine tmux-Sitzung auf dem Controller übersteht einen WLAN-Abbruch des Laptops. Siehe [OpenWrt-Neustart und Zeitplan](descriptions/commands/openwrt-reboot.md).

| Bereich | Verweise |
|---|---|
| Sicherung | [Befehl](descriptions/commands/backup.md), [Playbooks](playbooks/backup/) für Controller-Konfiguration, Cron, fstab und OpenWrt |
| Netzwerk | [OpenWrt-Playbooks](playbooks/network/openwrt/) für Konfigurationen, Pakete und WLAN-Clients |
| Speicher | [TrueNAS-Routen](descriptions/commands/truenas-routing.md), [ZFS-Eigenschaften](descriptions/commands/zfs-optimize.md) |

Der Wrapper `install.sh` setzt intern `--profile Homelab`; `install-controller --allgm PFAD` wählt einen lokalen Allgm-Checkout. Vertrauens- und Ausführungsvoraussetzungen unterscheiden sich; Optionen und Hinweise zu lokalen Checkouts stehen in der [Installation](INSTALL.de.md).

## Updates und Fehlerdiagnose

Update zunächst als Vorschau ausführen, Plan und Konflikte prüfen und erst dann den exakten Plan-Hash anwenden. Bereits registrierte Module mitgeben. Controller sichern und Wiederherstellung vorher testen. `bin/control module-versions` und `bin/control list` zeigen den installierten Stand; [Installation](INSTALL.de.md#update-prüfung-und-rückweg) erläutert Prüfung und Rückweg. Der Rückweg schreibt Controller-Code und macht Änderungen auf Zielsystemen nicht rückgängig. Fehlen Bootstrap oder Schlüssel, Vertrauensbasis einrichten statt Prüfung zu umgehen.

## Sicherheit und Dokumentation

Keine Zugangsdaten, Inventare oder privaten Daten veröffentlichen. SSH und Rechteausweitung auf freigegebene Ziele beschränken. Auswirkungen jedes Auftrags vorab prüfen; Vorschau oder Check machen Änderungen nicht rückgängig. Sicherheitslücken vertraulich gemäß [SECURITY.md](SECURITY.md) melden.

[Installation](INSTALL.de.md) · [Bestehende Debian-Installations- und Migrationsanleitung](descriptions/configurations/installation-homelab.md) · [Befehle](descriptions/commands/) · [Playbooks](descriptions/playbooks/) · [Rollen](descriptions/roles/) · [Changelog](descriptions/releases/homelab.md) · [Releases](https://github.com/v4z00/Ansible-Homelab/releases) · [MIT-Lizenz](LICENSE)

## Ökosystem

| Projekt | Aufgabe |
|---|---|
| [Ansible-Allgm](https://github.com/v4z00/Ansible-Allgm/blob/main/README.de.md) | Controller-Basis, Inventar und signierte Updates |
| [Ansible-Homelab](README.de.md) | Ergänzende Infrastrukturrollen für den Controller |
| [Ansible-TUI](https://github.com/v4z00/Ansible-TUI/blob/main/README.de.md) | Terminaloberfläche, Katalog und Aufträge |
| [Ansible-SSS](https://github.com/v4z00/Ansible-SSS/blob/main/README.de.md) | Geheimnisteilung als eigenes Projekt oder Add-on |
| [Windows-Core-DC](https://github.com/v4z00/Windows-Core-DC/blob/main/README.de.md) | PowerShell-Werkzeuge für Domänencontroller |
| [V4Z00-Mail-Relay](https://github.com/v4z00/V4Z00-Mail-Relay/blob/main/README.de.md) | SMTP-Relay mit Postfix und Compose (WIP) |
