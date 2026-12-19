# Homelab-Addon installieren und aktualisieren

Voraussetzung ist ein eigenständiger Allgm-Controller auf Debian 12 oder 13. Installiert wird ausschließlich ein signiertes Paar aus demselben Release-Kanal: Allgm ab 1.1.12 **mit `Homelab-Addon` im signierten Herausgeberkatalog** und ein signiertes `Homelab-Addon` ab 1.0.0. Die in der Staging-CI geprüften Commits allein sind keine installierbaren Releases.

Wenn das Paar verfügbar und Allgms Herausgeber für diesen Kanal unabhängig geprüft ist, im installierten Controller-Verzeichnis ausführen:

```sh
sudo bin/control addon add Homelab-Addon=https://github.com/v4z00/Ansible-Homelab.git
```

Allgm erkennt Repository und Modul-ID anhand seines signierten Katalogs und verwendet den bereits autorisierten Kanalschlüssel. Eine separate Herausgeber-Schlüsseldatei ist nicht nötig. Der Add-on-Befehl verwendet den Kanal des installierten Allgm-Releases. Den Plan prüfen und denselben Befehl erst nach Freigabe mit `--apply PLAN_SHA256` ausführen.

`bin/control doctor`, `bin/control modules-check` und `bin/control update-check --check --offline` prüfen die Installation. Nur die benötigten Werte aus dem [Einstellungsbeispiel](examples/homelab/settings.example.yml) in die privaten Variablen übernehmen. Weitere Updates über Allgms gemeinsamen signierten Plan mit `bin/control update-check --remote` und `--apply` durchführen. Auf isolierten Staging-Controllern `--staging` und die zugehörige Vertrauensregel durchgängig verwenden.

## Ehemaliges Overlay

`Homelab-Addon` ist die Modul-ID in den neuen signierten Tags; `Homelab` bezeichnet das ehemalige Overlay. Beide IDs verwenden dasselbe Repository und denselben Tag-Namensraum, sind aber nicht austauschbar. Gehört der neueste Tag eines Kanals zu `Homelab-Addon`, lehnt ein alter `Homelab`-Client diesen ab und fällt nicht auf einen älteren Tag zurück.

Für ein bestehendes Overlay ist eine getrennt freizugebende manuelle Umstellung nötig: Controllersicherung und Rückweg verifizieren, aktive Moduleinstellungen und Cron-Einträge prüfen und einen sauberen Allgm-Controller für das Add-on vorbereiten. Eine automatische Umstellung gibt es nicht.
