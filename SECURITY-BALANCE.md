# Sicherheit mit Augenmaß

Das Add-on folgt dem [Allgm-Vertrag](https://github.com/v4z00/Ansible-Allgm/blob/staging/SECURITY-BALANCE.md).

1. Verifizierbare Automatik erhalten. Allgm besitzt Installer, Updates, Sicherungsziel und Aufbewahrung, Statusmeldungen und Zeitpläne; es prüft die kanonische Policy auch für Add-on-Aliasse bei Planung und Ausführung.
2. Eigene Infrastruktur nur mit bekannten SSH-Hostkeys oder geprüftem TLS ansprechen. Der OpenWrt-Backup-Transport nutzt Allgms `trusted_source.py`; Inventaroptionen dürfen dessen SSH-Schutz nicht überschreiben.
3. Bestehende Drittanbieter-Pins beibehalten; eine neue Quelle oder ein neuer Vertrauensweg braucht getrennte Prüfung.
4. Nur das signierte Paar im gleichen Release-Kanal installieren. Allgm verifiziert Quelle und Modul-ID `Homelab-Addon` und verwendet den bereits autorisierten Kanalschlüssel. Altprofil-Tags mit Modul-ID `Homelab` sind dafür ungültig.
5. Deaktivierte Features und nicht zuständige optionale Hooks sind erwartete Skips. Fehler eines verarbeiteten Ziels bleiben im Exitstatus und in den konfigurierten Allgm-Meldungen erhalten; unabhängige Ziele werden weiterbearbeitet. Neustartwellen sind voneinander abhängig und stoppen, wenn ein AP nicht wieder erreichbar ist.
6. Nur notwendige Eingaben verlangen; Ziel, Port und Identität aus der geprüften Konfiguration verwenden.
7. Eigenständige OpenWrt-Neustarts sind standardmäßig Erinnerungen. Der geprüfte Zeitplan darf den Handler nur bei explizitem `mode: automatic` aufrufen. Vor einer echten Aktivierung gilt die separate betriebliche Freigabe; manuell bleiben Zielangabe und Einzelfreigabe erforderlich. Nach-Update-Neustarts werden dadurch nicht aktiviert.
8. Das Add-on besitzt ausschließlich seinen Mount und seine deklarierten Exporte. Es ersetzt keine Kerndateien.
9. Keine zweite Download-, Hostkey-, Backup- oder Benachrichtigungsinfrastruktur einführen. Unbekannte oder veränderte Vertrauensdaten nicht umgehen.

Sicherheitsmeldungen: [SECURITY.md](SECURITY.md).
