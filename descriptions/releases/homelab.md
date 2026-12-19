# Changelog

## 1.0.0 – 2026-12-19

`Homelab-Addon` is an optional module for Allgm 1.1.12 or later. Its own
mount and exports retain OpenWrt including backup, TrueNAS routing and Zsh.
Allgm provides general backups, notifications, time planning and ZFS.
OpenWrt restarts and Wi-Fi commands are schedulable as approval reminders
only. See [installation](../../INSTALL.md) for the manual operator cutover.

The required pair CI uses Allgm commit `165b3631e858d94aaa47974403abd54e5ace610b`.
OpenWrt restarts default to a reminder and can run from a separately authorized
schedule with explicit `mode: automatic`. The former monthly time, default
router group and ordered waves are preserved.
OpenWrt backup supports a router-free retention preview. The paired Allgm
publisher verifies receipts from private local storage before SMB cleanup.
For signed installation, an Allgm release with the updated catalog reuses
the SSH signer verified on the designated Homelab predecessor tag in the
same channel. No separate publisher-key file is needed.

## 0.5.12 – 2026-12-19

Homelab's package and CI are paired with Allgm 1.1.11, including the Checkmk artifact verification and settings metadata. Review and update both together. Existing Homelab settings and tasks are unchanged; see Allgm's `checkmk-download` help for the one-time setup for automatic Checkmk downloads.

Homelab-Paket und CI sind auf Allgm 1.1.11 abgestimmt, einschließlich der Checkmk-Artefaktprüfung und der Einstellungsmetadaten. Beide gemeinsam prüfen und aktualisieren. Vorhandene Homelab-Einstellungen und Aufgaben bleiben unverändert; die einmalige Einrichtung automatischer Checkmk-Downloads steht in der Allgm-Hilfe zu `checkmk-download`.

## 0.5.11 – 2026-12-18

Homelab's package and CI use the paired Allgm 1.1.10 source. Review and update both together; no Homelab settings change is required.

Homelab-Paket und CI verwenden den zugehörigen Allgm-Quellstand 1.1.10. Beide gemeinsam prüfen und aktualisieren; keine Änderung an den Homelab-Einstellungen erforderlich.

## 0.5.10 – 2026-12-16

`bin/control backup-retention-preview` shows which backups retention would keep, remove or protect, without changing the storage. Each candidate is checked again before removal. Storage errors during cleanup are reported and partly removed folders stay protected. `backup_retention_enabled: false` turns removal off.

`SCRIPT_JOBS_CALLBACK=0` now also applies to the backup wrapper: nothing is recorded centrally and one direct completion report is sent.

Before the first backup run after updating from 0.5.8 or earlier, run the preview, take a snapshot of the storage and test a restore from a separate copy.

`bin/control backup-retention-preview` zeigt, welche Sicherungen die Aufbewahrung behalten, löschen oder schützen würde, ohne den Speicher zu ändern. Jeder Löschkandidat wird vor dem Löschen erneut geprüft. Speicherfehler beim Bereinigen werden gemeldet, teilweise entfernte Ordner bleiben geschützt. `backup_retention_enabled: false` schaltet das Löschen ab.

`SCRIPT_JOBS_CALLBACK=0` gilt jetzt auch für den Backup-Wrapper: Es wird nichts zentral erfasst und genau eine direkte Abschlussmeldung gesendet.

Vor dem ersten Backup nach einem Update von 0.5.8 oder älter die Vorschau starten, einen Snapshot des Speichers anlegen und die Wiederherstellung aus einer getrennten Kopie testen.

## 0.5.9 – 2026-12-16

Backup retention preserves intact archives if a newer archive is empty or damaged. Recovery-share files are excluded from backup archives.

Die Backup-Aufbewahrung erhält intakte Archive, wenn ein neueres Archiv leer oder beschädigt ist. Wiederherstellungsanteile werden aus Backup-Archiven ausgeschlossen.

## 0.5.8 – 2026-12-06

Use the repository Ruff rules and grouped staging dependency updates.

Nutzt die Ruff-Regeln des Repositories und gruppierte Abhängigkeitsupdates für Staging.

## 2026-12-06 – CI and dependencies / CI und Abhängigkeiten

CI checks repository Ruff settings and formatting. Weekly grouped dependency updates target staging.

CI prüft die Ruff-Regeln des Repositories und die Formatierung. Wöchentlich gruppierte Abhängigkeitsupdates zielen auf staging.

## 0.5.7 – Backup notifications / Backup-Benachrichtigungen

The backup completion report uses Allgm's `backup` route with mail, ntfy
and Telegram. Existing Telegram delivery and its TLS setting are migrated.
Update Allgm and Homelab together.

Der Backup-Abschlussbericht verwendet die Allgm-Route `backup` mit Mail,
ntfy und Telegram. Bestehende Telegram-Einstellungen einschließlich TLS
werden übernommen. Allgm und Homelab gemeinsam aktualisieren.

## 0.5.6 – Verify archive publication before reporting backup success

CI checks the profile on Ubuntu and Debian 12/13.

Backup previews honor the supplied inventory and limit. A backup run reports success only after publishing an archive. New archives require restricted destination permissions. The Linux fetch uses the same escalation as archive creation.

Zsh deployments verify TLS by default and report explicit opt-outs. Fresh Oh My Zsh installations use a commit-pinned installer verified with SHA-256. Powerlevel10k checks out a pinned commit. Custom Oh My Zsh installer URLs must include the commit in their path and use a matching SHA-256. [Zsh configuration](../playbooks/playbooks__zsh.md)

Zsh-Deployments prüfen TLS standardmäßig und melden explizite Ausnahmen. Neuinstallationen von Oh My Zsh verwenden einen per Commit und SHA-256 geprüften Installer. Powerlevel10k verwendet einen festen Commit. Eigene Installer-URLs benötigen den Commit im Pfad und die passende SHA-256-Prüfsumme. [Zsh-Konfiguration](../playbooks/playbooks__zsh.md#parameter-und-maschinenlesbarer-vertrag)

## 0.5.5 – SSH-signed releases

Require release tag verification before downloading controller updates.

## 0.5.4 – Refresh the composed job reporting checks

Seal the shared systemd profile support from Allgm 0.9.33.
Existing site settings carry forward.

## 0.5.3 – Compose with the shared Windows baseline

Update the Homelab command catalog and offline verification data for
Allgm 0.9.32. The shared `windows-base` and `base-all` commands are available
after updating Allgm. Existing site settings carry forward.

## 0.5.2 – Refresh checksums for Windows pilot notes

Compose the profile with the Allgm 0.9.29 documentation update. No
configuration changes are required.

## 0.5.1 – Windows-ready controller profile

Composes the Homelab profile and its offline checks with Allgm 0.9.28.
The update makes the shared Windows tooling available. To prepare WinRM and
SSH password hashing on an existing controller, run `bin/setup-runtime`.
Windows deployments remain opt-in for each host and use private inventory
settings and the matching signed library where required.

## s0.5.1 – Verify the composed Windows manifest offline

The Homelab checker now seals the Windows foundation manifest from Allgm in
its composed release. This completes local validation without network access.

## s0.5.0 – Windows automation and scoped host monitoring

Compose Homelab with Allgm 0.9.5. Windows hosts use HTTPS/Kerberos access,
separate bootstrap and Checkmk agent paths, PowerShell scheduled profiles,
and local SQLite history. Windows security alerts default to Telegram.
Linux profile assignments and controller notification settings carry forward.

Windows deployment remains opt-in per host. Use `bin/setup-runtime` for WinRM
and prepare the pinned SQLite artifact before deploying Windows jobs. Telegraf
remains available through the Linux workflow. Policy links, site variables and
private script deployments remain local to the environment.

## 0.4.15 – Compose builds and quieter service summaries

Align checks with Allgm 0.8.13 and job module 0.5.5. Healthy systemd observations remain queryable without routine report entries. Docker deployment builds local images; updates retry registry pulls before container changes. The boolean `docker_compose_build` defaults to true and can be disabled in private host/group variables. Existing mandatory checks remain; no automatic host or cron migration.

## 0.4.14 – English documentation and language selection

The English README now walks through a maintenance run. Catalog pages open in English and include the German text. New installations suggest a language from the locale and accept an explicit choice. Existing controllers without a language preference still use German.

## Previous releases

### 0.4.13

Align checks with Allgm 0.8.11, job module 0.5.4 and checker 1.5.4. Generated units use valid path syntax. Preview service profiles with `--check`; installing the controller does not enable services or rewrite cron.

### s0.4.12

Align with Allgm s0.8.10 and job module 0.5.3. Job reporting supports multiple cron windows and configurable observation periods. Standalone service deployments use the full root defaults.

### s0.4.11

Align with Allgm s0.8.9. Numeric time fields in local Ansible variables are valid for service profiles.

### s0.4.10

Align with Allgm s0.8.8 and job module 0.5.1. Explicit service profiles can use their own account, libraries and private JSON rendered from host variables.

### s0.4.9

Align with Allgm s0.8.7 and checker 1.5.4. Operators can explicitly migrate a local extension register to `.local/extensions`; updates retain its current location.

### s0.4.8

Align with Allgm s0.8.6 and job module 0.5.0 for profile-based private directories and systemd units. Review private sources and preview the deployment before selecting services.

### s0.4.7

Use the base systemd profile status checks for explicitly selected services. Existing hosts require no changes without a profile selection.

### s0.4.6

Align with Allgm s0.8.4 for read-only discovery of custom services. No host deployment or cron changes are required.

### s0.4.5

Align with Allgm s0.8.3. Pending delivery channels survive interruptions and partially answered host queries are reported as incomplete.

### 0.4.4

Dedicated task files for each OpenWrt operation. TrueNAS routing accepts a single IPv4 or IPv6 address or an empty value to remove the entry. Backup and schedules examples match release defaults.

### s0.4.4

Preview of the OpenWrt task split, validated TrueNAS addresses and aligned backup and schedule defaults.

### 0.4.3

Supports Allgm 0.8.1, Git add-ons and German or English controller output. Review the [base migration procedure](https://github.com/v4z00/Ansible-Allgm/blob/main/descriptions/commands/update-check.md) for older controllers.

### s0.4.3

Align installer and local package checks with Allgm s0.8.1. Custom commands, Git add-ons and archiving are documented in the [extension guide](https://github.com/v4z00/Ansible-Allgm/blob/staging/EXTENDING.md).

### s0.4.2

Use the shared Docker, Apache and Checkmk backup settings from Allgm s0.8.0. Existing absolute paths take precedence.

### s0.4.1

Align with Allgm s0.7.0 for local package registers. The checker reports when an older register needs the documented migration.

### s0.4.0

The profile inherits the controller language. Configuration and TUI command descriptions support German and English.

### s0.3.2

Align with Allgm s0.5.0. Register SSS once in local `versions.txt` if required. Add-on update and rollback run alongside the profile.

### s0.3.1

The installer forwards add-on URLs and optional token-file paths to the base. Profile verification supports the add-on-aware checker.

### s0.3.0

Backup steps and early failures can feed the central job summary. Without central reporting the previous notification path remains active. Set up Allgm 0.4.0 and explicitly choose a summary schedule. An update alone leaves cron untouched.

### 0.2.3

Inspect installed modules with `bin/control module-versions`; the profile uses checksums for Allgm 0.3.1.

### 0.2.2

My first GitHub release. Adds backup, OpenWrt and storage playbooks to Allgm 0.3.0. Monthly AP restarts run in waves with the admin AP last. TrueNAS routing and ZFS settings can use privilege escalation.

<details>
<summary>Deutsch · frühere Versionshinweise</summary>

## 0.4.13 – Korrigierte Dienstpfade

Diese Freigabe bündelt die Prüfdaten-Anpassungen seit 0.4.4 für Allgm 0.8.11 mit Jobmodul 0.5.4 und Controller-Prüfer 1.5.4. Zentrale Berichte, explizite private Dienstprofile und wiederkehrende Cronfenster verwenden damit die freigegebene gemeinsame Basis.

Bestehende Hostvariablen, private Skriptquellen und Zeitpläne bleiben maßgeblich. Neue Dienstprofile werden separat ausgewählt und zuerst mit `--check` geprüft; das Controllerupdate aktiviert keine Dienste und stellt keine Cronjobs um. Eine gewünschte Registermigration erfolgt separat mit Vorschau und Sicherung über die [Anleitung der Basis](https://github.com/v4z00/Ansible-Allgm/blob/main/descriptions/commands/update-check.md).

Prüfdaten passen zu Allgm s0.8.11 / Jobmodul 0.5.4. Neu erzeugte systemd-Units
verwenden die gültige Syntax für Arbeitsverzeichnis und PID-Datei.
Keine automatische Dienstaktivierung.

## s0.4.12 – Mehrere Cronfenster und Dienststandardwerte

Prüfdaten passen zu Allgm s0.8.10 / Jobmodul 0.5.3. Die Statusprüfung unterstützt
mehrere tägliche bzw. häufige Termine und konfigurierbare Beobachtungsfristen.
Das eigenständige Dienstdeployment nutzt seine Root-Standardwerte vollständig.
Keine automatische Jobauswahl, Änderung der Zeitpläne oder Prozessbeendigung.

## s0.4.11 – Korrigierte Zahlenprüfung für Dienstprofile

Prüfdaten passen zu Allgm s0.8.9 / Jobmodul 0.5.2. Numerische Zeitwerte aus
lokalen Ansible-Variablen werden bei der Profilprüfung korrekt angenommen.
Bestehende Auswahl und Aktivierung bleiben unverändert.

## s0.4.10 – Private Dienstprofile der gemeinsamen Basis

Prüfdaten passen zu Allgm s0.8.8 / Jobmodul 0.5.1. Optionale Profil-Libraries
und private, aus Hostvariablen gerenderte JSON-Konfiguration unterstützen getrennte
Dienstbenutzer. Keine automatische Auswahl, Aktivierung oder Rechteerweiterung.

## s0.4.9 – Registerablage der gemeinsamen Basis

Prüfdaten passen zu Allgm s0.8.7 / Prüfer 1.5.4. Lokale Zusatzregister können
bei ausdrücklicher Umstellung unter `ansible/.local/extensions` liegen. Bestehende
Ablagen bleiben erhalten; beim Update wird nichts automatisch verschoben.

## s0.4.8 – Private Dienstprofile aus der Basis

Die Prüfsummen passen zu Allgm s0.8.6 / Jobmodul 0.5.0. Private Quellordner
lassen sich je Profil unter einem expliziten Zielpfad bereitstellen; systemd-Units
entstehen aus Profilwerten. Listenprofile bleiben reine Statusanbindungen.
Keine Dienst-/Cronumstellung durch ein Controllerupdate. Vor Nutzung die privaten
Quellen prüfen und den gezielten Aufruf zuerst mit `--check` ausführen.

## s0.4.7 – Systemd-Statusprofile der gemeinsamen Basis

Die Pruefsummen passen zu Allgm s0.8.5 und Jobmodul 0.4.3. Das bestehende
Skript-Deployment kann explizit gewaehlte systemd-Profile in dieselbe SQLite-/
Summary-Auswertung aufnehmen. Keine automatische Diensterkennung aus Dateien,
keine Service- oder Cronumstellung durch die reine Statusanbindung.
Ohne konfigurierte Profilauswahl ist fuer bestehende Hosts nichts zu tun.

## s0.4.6 – Lesende systemd-Bestandsabfrage der Basis

Die Prüfsummen passen zu Allgm s0.8.4 mit dem eigenständigen Sammler für
Custom-/Skriptservices. Kein Unitwechsel, Hostdeployment oder Cronupdate.

## s0.4.5 – Jobberichte mit der korrigierten Basis

Die Prüfsummen passen zu Allgm s0.8.3. Die Basis erhält offene Versandkanäle bei
Abbrüchen und weist unvollständige Ansible-Abfragen auch bei Teilantworten aus.
Keine neue Konfiguration, kein Hostdeployment und keine Cronumstellung nötig.

## 0.4.4 – OpenWrt-Aufgaben und TrueNAS-Zieladressen

Jede OpenWrt-Operation hat eine eigene Taskdatei. Für den TrueNAS-Eintrag in der Hosts-Datei werden einzelne IPv4- und IPv6-Adressen akzeptiert. Ein leerer Wert entfernt den Eintrag wie bisher. Im Einstellungsbeispiel entsprechen Backup und Zeitpläne jetzt den bestehenden Release-Defaults.

## s0.4.4 – OpenWrt-Aufgaben und TrueNAS-Zieladressen

Jede OpenWrt-Operation hat eine eigene Taskdatei. Für den TrueNAS-Eintrag in der Hosts-Datei werden einzelne IPv4- und IPv6-Adressen akzeptiert. Ein leerer Wert entfernt den Eintrag wie bisher. Im Einstellungsbeispiel entsprechen Backup und Zeitpläne jetzt den bestehenden Release-Defaults.

## 0.4.3 – Homelab mit Allgm 0.8.1

Das Profil unterstützt die neue gemeinsame Basis, optionale Git-Add-ons und die deutsch- und englischsprachige Bedienung. Vor dem ersten Wechsel eines älteren Controllers den [Migrationsweg der Basis](https://github.com/v4z00/Ansible-Allgm/blob/main/descriptions/commands/update-check.md#sss-aus-einem-älteren-controller-übernehmen) prüfen.

## s0.4.3 – Erweiterungen mit der gemeinsamen Basis pflegen

Das Profil übernimmt die Prüfsummen der Basis s0.8.1 für Installation und lokale Einmalpakete. Die Beispiele für eigene Befehle, Git-Add-ons und die Archivierung stehen im [Entwicklerleitfaden](https://github.com/v4z00/Ansible-Allgm/blob/staging/EXTENDING.de.md).

## s0.4.2 – Betriebspfade der gemeinsamen Basis

Das Profil verwendet die neuen Einstellungen der Basis s0.8.0 für Docker, Apache und das Checkmk-Backup. Bestehende absolute Pfadangaben haben weiter Vorrang.

## s0.4.1 – Lokale Pakete auf der neuen Basis

Das Profil übernimmt den Registerprüfer aus Allgm s0.7.0. Bei alten lokalen
Freigaben meldet der Checker den nötigen Migrationsschritt. Der Ablauf steht
in der Beschreibung `descriptions/commands/update-check.md`
auf dem installierten Controller.

## s0.4.0 – Zweisprachige Controlleransicht

Das Homelab-Profil übernimmt die Sprachwahl aus der Basis. Der Konfigurationsdialog
und die Befehlsbeschreibungen für die TUI unterstützen Deutsch und Englisch.

## s0.3.2 – Optionale SSS-Installation

Das Homelab-Profil verwendet die Basis s0.5.0. Wer den SSS-Notfallkoffer braucht,
registriert ihn einmal in der lokalen `versions.txt`. Die Profilprüfung folgt
dem gemeinsamen Update und Rollback.

## s0.3.1 – Git-Add-ons mit dem Homelab-Profil installieren

Der Installer reicht `--addon NAME=HTTPS_URL` und `--addon-token-file NAME=PFAD` an die Basis weiter. Die Profil-Prüfsummen passen zum Add-on-fähigen Checker.

## s0.3.0 – Backup-Ergebnisse in der zentralen Zusammenfassung

26. November 2026

Der Backup-Wrapper erfasst seine Teilabläufe und Vorabfehler im eingerichteten
Jobcontroller. Die zentrale Summary ersetzt dann die zusätzliche Backupmeldung.
Ohne Controlleranbindung bleibt das bisherige Verhalten erhalten.

Für die zentrale Erfassung zuerst Ansible-Allgm 0.4.0 bereitstellen und die
Jobcontroller-Einrichtung mit den vorhandenen Kanalwerten und einem ausdrücklich
gewählten Summary-Zeitplan durchführen. Das Update allein ändert keine Cronjobs.

## 0.2.3 – Versionsanzeige für Controller-Module

Die Prüfsummen für den Versionsbefehl aus Allgm 0.3.1 sind nachgezogen. Die Modulstände lassen sich mit `bin/control module-versions` anzeigen.

## 0.2.2 – Mein Start mit GitHub

24. November 2026

Hier beginnt mein Changelog für das Homelab. Die Erweiterung baut auf Ansible-Allgm auf und bringt die Playbooks für Backups, OpenWrt und Storage mit.

- OpenWrt-APs können beim Monatsneustart in Gruppen laufen. Der Admin-AP kommt zuletzt, der Lauf bleibt in tmux erreichbar.
- Das TrueNAS-Routing und das Setzen von ZFS-Eigenschaften verwenden bei Bedarf erhöhte Rechte.
- Die Prüfsummen sind mit der gemeinsamen Basis 0.3.0 abgeglichen.

</details>
