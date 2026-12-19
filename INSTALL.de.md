# Homelab-Addon installieren und aktualisieren

Voraussetzung ist ein eigenständiger Allgm-Controller ab 1.1.12 auf Debian 12 oder 13. Sobald signierte Releases beider Module verfügbar sind und der öffentliche Herausgeberschlüssel für den Kanal unabhängig geprüft wurde, vom Controller aus Allgms Installer nutzen:

```sh
bin/control addon add Homelab-Addon=https://github.com/v4z00/Ansible-Homelab.git \
  --publisher-key Homelab-Addon=/pfad/zum/geprüften-öffentlichen-schlüssel
```

Den Plan prüfen und denselben Befehl erst nach Freigabe mit `--apply PLAN_SHA256` ausführen. `Homelab-Addon` ist die Release-Identität, `Homelab` die Kennung des alten Overlays. Ein Staging-Commit allein ist kein signiertes Release. Das Add-on nutzt Installer und Vertrauensablage von Allgm.

`bin/control doctor`, `bin/control modules-check` und `bin/control update-check --check --offline` prüfen die Installation. Nur die benötigten Werte aus dem [Einstellungsbeispiel](examples/homelab/settings.example.yml) in die privaten Variablen übernehmen. Weitere Updates über Allgms gemeinsamen signierten Plan mit `bin/control update-check --remote` und `--apply` durchführen. Auf isolierten Staging-Controllern `--staging` und die zugehörige Vertrauensregel durchgängig verwenden.

Für ein bestehendes Overlay ist eine getrennte manuelle Umstellung nötig: Controllersicherung und Rückweg verifizieren, aktive Moduleinstellungen und Cron-Einträge prüfen und einen sauberen Allgm-Controller für das Add-on vorbereiten. Das Add-on erkennt, ändert und konvertiert weder das Overlay noch dessen Cron-Einträge.
