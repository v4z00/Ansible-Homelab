# Ansible-Homelab

[Deutsch](README.de.md) · [English](README.md) · [Staging-CI](https://github.com/v4z00/Ansible-Homelab/actions/workflows/ci.yml?query=branch%3Astaging)

`Homelab-Addon` ist ein optionales Add-on für [Ansible-Allgm](https://github.com/v4z00/Ansible-Allgm) ab Version 1.1.12. Es enthält OpenWrt-Prüfungen, Konfiguration und Sicherung, die TrueNAS-Namenszuordnung sowie die Zsh-Bereitstellung. Allgm stellt Installer, allgemeine Sicherungen, Meldungen, ZFS und Zeitpläne bereit.

| Aufgabe | Einstieg |
|---|---|
| Installation und Updates | [Signierte Installation](INSTALL.de.md) |
| Einstellungen | [Beispiel für private Einstellungen](examples/homelab/settings.example.yml); Features sind standardmäßig aus |
| OpenWrt-Backup | [`bin/control openwrt-backup --limit HOST`](descriptions/commands/openwrt-backup.md) |
| OpenWrt-Neustart | [Einzelfreigabe und monatliche Erinnerung](descriptions/commands/openwrt-reboot.md) |
| TrueNAS und Zsh | [TrueNAS-Namenszuordnung](descriptions/commands/truenas-routing.md) · [Zsh](descriptions/commands/zsh.md) |
| Pflege | [Sicherheit mit Augenmaß](SECURITY-BALANCE.md) · [Changelog](descriptions/releases/homelab.md) |

Der eigene Mount liegt unter `playbooks/homelab/`; die exportierten Befehle und Hooks ersetzen keine Allgm-Dateien. Die Umstellung einer vorhandenen Overlay-Installation erfolgt separat, manuell und nach einer geprüften Sicherung.

Installiert wird nur das [signierte Paar](INSTALL.de.md): Das Allgm-Release muss `Homelab-Addon` als bekannte Quelle führen und das Homelab-Release muss für diese Modul-ID signiert sein. Allgm verwendet den autorisierten Kanalschlüssel weiter.
