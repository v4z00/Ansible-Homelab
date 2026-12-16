# Run a backup with completion notification

Run: `bin/control backup [options]`.

Aliases: `backup-full`, `backup`.

Feature: `backup`.

Registry prerequisites:
- `lib/control/helpers.sh`
- `playbooks/backup/run_ansible_backup.sh`

## Assign backup sources

Assign target hosts locally to the inventory groups `bond_monitor_backup_hosts` and `certificate_backup_hosts`. Specify absolute source paths in `bond_monitor_backup_paths` and `certificate_backup_paths`.

## What an archive contains

Source paths are used literally; `$`, `~` and `*` are not expanded. Symlinks are stored as links, so add the link target as a source if you need its content. A source set without any non-empty file fails before transfer. The controller checks the archive again before publishing it and before retention runs. A failed check leaves the storage unchanged.

SSS secrets never belong in a backup. File backups skip:

- `/root/rescue/SSS/ausgaben`, including through a symlinked parent or bind mount
- copied sets with an SSS `manifest.json` or an `UNVOLLSTAENDIG` marker
- files up to 1 MiB that contain an SSS1 or SSS2 share as UTF-8 or UTF-16 text, even if wrapped across lines

Skipped entries are listed under `excluded_sss_secrets` in `CONTROLLER-BACKUP.json`. Naming a protected path as a source stops the backup. Sets packed into ZIP, TAR or PDF files and larger files are not detected. The private SSS settings (`/root/sss-config`, `/root/rescue/SSS/config.json`) contain names and contact details and remain in a `/root` backup.

Archives created before this rule may contain SSS output. Check and remove them by hand, and generate a new set if others could read them.

## Retention

Each host and backup type has its own retention with `days`, `weeks` and `months` in `backup_retention`. The newest intact archive always stays. Every run reads all archives of that host and type and verifies their checksums before choosing what to keep. Only archives with a matching manifest and checksum count towards retention or are removed. Archives that are damaged, changed or without data stay in place and appear under `protected`. Foreign folders, links, extra files and invalid manifests are also left alone. `protected` gives the reason for each entry. If the new archive cannot be verified after publication, the run fails and removes nothing.

Each candidate is checked again right before removal. If the storage fails during removal, the run stops cleaning up, reports the folder under `failed` and returns an error. The new archive is already published. Later runs protect a partly removed folder; check and remove it by hand.

[`backup-retention-preview`](backup-retention-preview.md) shows the same decisions without changing the storage. `backup --check` only lists target hosts. Set `backup_retention_enabled: false` in the local settings to keep publishing archives without removing any.

Earlier versions did not recognize their own archives and never removed any. The first run after the update can therefore delete many expired archives. Run the preview, check `backup_retention`, take a snapshot of the storage and test a restore from a separate copy first.

## Restore

There is no automatic restore. Unpack into a new, empty directory and copy back only what you need. Run this as root on the target host:

```sh
backup=/path/to/controller-auto-TIMESTAMP-ID
sha256sum "$backup/backup.tar.gz"
grep backup.tar.gz "$backup/manifest.json"
restore=$(mktemp -d)
tar -xpzf "$backup/backup.tar.gz" -C "$restore"
cat "$restore/CONTROLLER-BACKUP.json"
```

Continue only if both checksums match. Compare the files with the running system, for example with `diff -r`, and back up the current state before overwriting anything. `CONTROLLER-BACKUP.json` is missing from OpenWrt archives; restore those on the router with `sysupgrade -r`. Remove the temporary directory afterwards because it can contain credentials.

## Parameters

## Sources and maintenance

- `bin/control.d/backup.json`
- `bin/control.d/backup.sh`
- `playbooks/backup/tasks/linux.yml`
- `playbooks/backup/tasks/commit.yml`

## Central completion report

From Ansible-Allgm 0.4.0, with the job controller configured, the wrapper records all seven backup parts in its SQLite database. A failing part allows other backups to continue, but the wrapper returns nonzero. Missing inventory assignments before the first play also count as failures. The central summary includes these Ansible results. Set the new notification settings and configure the job controller to deliver a separate completion report through the `backup` route.

`SCRIPT_JOBS_CALLBACK=0` turns off central recording for a run, including failures before the first play. The wrapper then sends one direct completion report.

The standalone controller uses the same `backup` route. Existing Telegram settings and the backup-specific TLS flag carry forward. [Notification settings](../configurations/notifications.md) Updating code alone does not activate a new summary schedule or modify existing backup cron entries. For a pilot, query stored results before starting new backups.

<details>
<summary>Deutsch</summary>

# Backup mit Abschlussmeldung starten

Aufruf: `bin/control backup [Optionen]`.

Vorhandene Kurzformen: `backup-full`, `backup`.

Der Befehl gehört zum Feature `backup`.

Voraussetzungen laut Registry:
- `lib/control/helpers.sh`
- `playbooks/backup/run_ansible_backup.sh`

## Sicherungsquellen zuordnen

Ordne die gewünschten Hosts lokal den Inventory-Gruppen `bond_monitor_backup_hosts` und `certificate_backup_hosts` zu. Hinterlege die absoluten Quellpfade in `bond_monitor_backup_paths` und `certificate_backup_paths`.

## Inhalt eines Archivs

Quellpfade gelten wörtlich; `$`, `~` und `*` werden nicht ersetzt. Symlinks werden als Link gesichert. Wird der Inhalt gebraucht, muss das Linkziel selbst als Quelle eingetragen sein. Quellen ohne eine einzige nicht leere Datei führen vor der Übertragung zum Fehler. Der Controller prüft das Archiv vor der Veröffentlichung und vor der Retention erneut. Schlägt die Prüfung fehl, bleibt der Speicher unverändert.

SSS-Geheimnisse gehören in kein Backup. Dateisicherungen überspringen:

- `/root/rescue/SSS/ausgaben`, auch über einen verlinkten Elternordner oder Bind-Mount
- kopierte Sätze mit einer SSS-`manifest.json` oder der Markierung `UNVOLLSTAENDIG`
- Dateien bis 1 MiB, die einen SSS1- oder SSS2-Teil als UTF-8- oder UTF-16-Text enthalten, auch über mehrere Zeilen umbrochen

Übersprungene Einträge stehen unter `excluded_sss_secrets` in `CONTROLLER-BACKUP.json`. Ist ein geschützter Pfad selbst als Quelle eingetragen, bricht das Backup ab. Sätze in ZIP-, TAR- oder PDF-Dateien sowie größere Dateien werden nicht erkannt. Die privaten SSS-Einstellungen (`/root/sss-config`, `/root/rescue/SSS/config.json`) enthalten Namen und Kontaktdaten und bleiben Teil einer `/root`-Sicherung.

Ältere Archive können noch SSS-Ausgaben enthalten. Prüfe und entferne sie von Hand. Erzeuge einen neuen Satz, falls andere sie lesen konnten.

## Aufbewahrung

Für jeden Host und Backup-Typ gelten eigene Fristen mit `days`, `weeks` und `months` in `backup_retention`. Das neueste intakte Archiv bleibt immer erhalten. Jeder Lauf liest alle Archive dieses Hosts und Typs und prüft ihre Prüfsummen, bevor er die Auswahl trifft. Nur Archive mit passendem Manifest und passender Prüfsumme zählen für die Aufbewahrung oder werden gelöscht. Beschädigte, veränderte oder leere Archive bleiben liegen und stehen unter `protected`. Auch fremde Ordner, Links, zusätzliche Dateien und ungültige Manifeste bleiben unberührt. `protected` nennt zu jedem Eintrag den Grund. Lässt sich das neue Archiv nach der Veröffentlichung nicht bestätigen, schlägt der Lauf fehl und löscht nichts.

Jeder Löschkandidat wird unmittelbar vor dem Löschen erneut geprüft. Bei einem Speicherfehler beendet der Lauf die Bereinigung, nennt den Ordner unter `failed` und meldet einen Fehler. Das neue Archiv ist dann bereits veröffentlicht. Folgeläufe schützen teilweise entfernte Ordner; prüfe und entferne sie von Hand.

[`backup-retention-preview`](backup-retention-preview.md) zeigt dieselben Entscheidungen, ohne den Speicher zu ändern. `backup --check` listet nur Zielhosts. Mit `backup_retention_enabled: false` in den lokalen Einstellungen werden Archive weiter veröffentlicht, aber keine gelöscht.

Frühere Versionen haben ihre eigenen Archive nicht erkannt und nie gelöscht. Der erste Lauf nach dem Update kann deshalb viele abgelaufene Archive entfernen. Starte vorher die Vorschau, prüfe `backup_retention`, lege einen Snapshot des Speichers an und teste die Wiederherstellung aus einer getrennten Kopie.

## Wiederherstellung

Eine automatische Wiederherstellung gibt es nicht. Entpacke in einen neuen, leeren Ordner und kopiere nur das Benötigte zurück. Als root auf dem Zielhost:

```sh
backup=/pfad/zu/controller-auto-ZEITSTEMPEL-ID
sha256sum "$backup/backup.tar.gz"
grep backup.tar.gz "$backup/manifest.json"
restore=$(mktemp -d)
tar -xpzf "$backup/backup.tar.gz" -C "$restore"
cat "$restore/CONTROLLER-BACKUP.json"
```

Nur fortfahren, wenn beide Prüfsummen übereinstimmen. Vergleiche die Dateien mit dem laufenden System, etwa mit `diff -r`, und sichere den aktuellen Stand, bevor du etwas überschreibst. OpenWrt-Archive enthalten keine `CONTROLLER-BACKUP.json`; sie werden auf dem Router mit `sysupgrade -r` eingespielt. Lösche den temporären Ordner danach, er kann Zugangsdaten enthalten.

## Parameter für die TUI

## Quellen und Pflege

- `bin/control.d/backup.json`
- `bin/control.d/backup.sh`
- `playbooks/backup/tasks/linux.yml`
- `playbooks/backup/tasks/commit.yml`

## Zentraler Abschlussbericht

Ab Ansible-Allgm 0.4.0 und eingerichtetem Jobcontroller zeichnet der Wrapper alle
sieben Backupteile in dessen SQLite auf. Fehlerhafte Teile verhindern nicht die
übrigen Sicherungen; der Gesamtaufruf bleibt bei einem Fehler ungleich null.
Auch fehlende Inventory-Zuordnungen vor dem ersten Play werden als Fehler erfasst.
Die spätere zentrale Job-Zusammenfassung enthält diese Ansible-Ergebnisse.
Mit den neuen Benachrichtigungseinstellungen kann ein separat zugestellter
Abschlussbericht über die Route `backup` eingerichtet werden.

`SCRIPT_JOBS_CALLBACK=0` schaltet die zentrale Erfassung für einen Lauf ab, auch für
Fehler vor dem ersten Play. Der Wrapper sendet dann genau eine direkte Abschlussmeldung.

Ohne Jobcontroller läuft die Abschlussmeldung über dieselbe Route. Bestehende
Telegram-Einstellungen und der Backup-TLS-Schalter gelten weiter.
[Benachrichtigungseinstellungen](../configurations/notifications.md)
Das Codeupdate allein aktiviert keinen neuen Summary-Zeitplan und ändert keine
produktiven Backup-Crons. Ein Pilot sollte zuerst ohne neue Backupstarts die
bereits gespeicherten Ergebnisse abfragen.

</details>

<details>
<summary>Catalog metadata (JSON)</summary>

```json
{
  "schema_version": 1,
  "kind": "command",
  "ref": "backup",
  "title": "Vollstaendigen Backup-Wrapper inklusive Meldung starten",
  "documented": false,
  "fields": [],
  "constraints": [],
  "sources": [
    "bin/control.d/backup.json",
    "bin/control.d/backup.sh",
    "playbooks/backup/run_ansible_backup.sh",
    "playbooks/backup/tasks/linux.yml",
    "playbooks/backup/tasks/commit.yml"
  ],
  "source_hashes": {
    "bin/control.d/backup.json": "da3baa21b4a41986dfda5380d273cb177b7158df5a1e829796644f9c3fd6a4f8",
    "bin/control.d/backup.sh": "64a2959ac44fce911cf8726d05de0e080841789ce38fddba80a80a2577c7549b",
    "playbooks/backup/run_ansible_backup.sh": "31c28a00227f17846472f0df41021a7ff571b3432f1831841a7d2b0360e7c2b9",
    "playbooks/backup/tasks/linux.yml": "62d7bf2012674d9eb76a84ac2182c3e7f82191a14a76ab4bcbbae58d98a231e6",
    "playbooks/backup/tasks/commit.yml": "055f5f73f8940fa0615474ffaf808a33e196cdae17045538c27f1fbcf6788304"
  },
  "i18n": {
    "de": {
      "title": "Vollstaendigen Backup-Wrapper inklusive Meldung starten",
      "description": "# Backup mit Abschlussmeldung starten\n\nAufruf: `bin/control backup [Optionen]`.\n\nVorhandene Kurzformen: `backup-full`, `backup`.\n\nDer Befehl gehört zum Feature `backup`.\n\nVoraussetzungen laut Registry:\n- `lib/control/helpers.sh`\n- `playbooks/backup/run_ansible_backup.sh`\n\n## Sicherungsquellen zuordnen\n\nOrdne die gewünschten Hosts lokal den Inventory-Gruppen `bond_monitor_backup_hosts` und `certificate_backup_hosts` zu. Hinterlege die absoluten Quellpfade in `bond_monitor_backup_paths` und `certificate_backup_paths`.\n\n## Inhalt eines Archivs\n\nQuellpfade gelten wörtlich; `$`, `~` und `*` werden nicht ersetzt. Symlinks werden als Link gesichert. Wird der Inhalt gebraucht, muss das Linkziel selbst als Quelle eingetragen sein. Quellen ohne eine einzige nicht leere Datei führen vor der Übertragung zum Fehler. Der Controller prüft das Archiv vor der Veröffentlichung und vor der Retention erneut. Schlägt die Prüfung fehl, bleibt der Speicher unverändert.\n\nSSS-Geheimnisse gehören in kein Backup. Dateisicherungen überspringen:\n\n- `/root/rescue/SSS/ausgaben`, auch über einen verlinkten Elternordner oder Bind-Mount\n- kopierte Sätze mit einer SSS-`manifest.json` oder der Markierung `UNVOLLSTAENDIG`\n- Dateien bis 1 MiB, die einen SSS1- oder SSS2-Teil als UTF-8- oder UTF-16-Text enthalten, auch über mehrere Zeilen umbrochen\n\nÜbersprungene Einträge stehen unter `excluded_sss_secrets` in `CONTROLLER-BACKUP.json`. Ist ein geschützter Pfad selbst als Quelle eingetragen, bricht das Backup ab. Sätze in ZIP-, TAR- oder PDF-Dateien sowie größere Dateien werden nicht erkannt. Die privaten SSS-Einstellungen (`/root/sss-config`, `/root/rescue/SSS/config.json`) enthalten Namen und Kontaktdaten und bleiben Teil einer `/root`-Sicherung.\n\nÄltere Archive können noch SSS-Ausgaben enthalten. Prüfe und entferne sie von Hand. Erzeuge einen neuen Satz, falls andere sie lesen konnten.\n\n## Aufbewahrung\n\nFür jeden Host und Backup-Typ gelten eigene Fristen mit `days`, `weeks` und `months` in `backup_retention`. Das neueste intakte Archiv bleibt immer erhalten. Jeder Lauf liest alle Archive dieses Hosts und Typs und prüft ihre Prüfsummen, bevor er die Auswahl trifft. Nur Archive mit passendem Manifest und passender Prüfsumme zählen für die Aufbewahrung oder werden gelöscht. Beschädigte, veränderte oder leere Archive bleiben liegen und stehen unter `protected`. Auch fremde Ordner, Links, zusätzliche Dateien und ungültige Manifeste bleiben unberührt. `protected` nennt zu jedem Eintrag den Grund. Lässt sich das neue Archiv nach der Veröffentlichung nicht bestätigen, schlägt der Lauf fehl und löscht nichts.\n\nJeder Löschkandidat wird unmittelbar vor dem Löschen erneut geprüft. Bei einem Speicherfehler beendet der Lauf die Bereinigung, nennt den Ordner unter `failed` und meldet einen Fehler. Das neue Archiv ist dann bereits veröffentlicht. Folgeläufe schützen teilweise entfernte Ordner; prüfe und entferne sie von Hand.\n\n[`backup-retention-preview`](backup-retention-preview.md) zeigt dieselben Entscheidungen, ohne den Speicher zu ändern. `backup --check` listet nur Zielhosts. Mit `backup_retention_enabled: false` in den lokalen Einstellungen werden Archive weiter veröffentlicht, aber keine gelöscht.\n\nFrühere Versionen haben ihre eigenen Archive nicht erkannt und nie gelöscht. Der erste Lauf nach dem Update kann deshalb viele abgelaufene Archive entfernen. Starte vorher die Vorschau, prüfe `backup_retention`, lege einen Snapshot des Speichers an und teste die Wiederherstellung aus einer getrennten Kopie.\n\n## Wiederherstellung\n\nEine automatische Wiederherstellung gibt es nicht. Entpacke in einen neuen, leeren Ordner und kopiere nur das Benötigte zurück. Als root auf dem Zielhost:\n\n```sh\nbackup=/pfad/zu/controller-auto-ZEITSTEMPEL-ID\nsha256sum \"$backup/backup.tar.gz\"\ngrep backup.tar.gz \"$backup/manifest.json\"\nrestore=$(mktemp -d)\ntar -xpzf \"$backup/backup.tar.gz\" -C \"$restore\"\ncat \"$restore/CONTROLLER-BACKUP.json\"\n```\n\nNur fortfahren, wenn beide Prüfsummen übereinstimmen. Vergleiche die Dateien mit dem laufenden System, etwa mit `diff -r`, und sichere den aktuellen Stand, bevor du etwas überschreibst. OpenWrt-Archive enthalten keine `CONTROLLER-BACKUP.json`; sie werden auf dem Router mit `sysupgrade -r` eingespielt. Lösche den temporären Ordner danach, er kann Zugangsdaten enthalten.\n\n## Parameter für die TUI\n\n## Quellen und Pflege\n\n- `bin/control.d/backup.json`\n- `bin/control.d/backup.sh`\n- `playbooks/backup/tasks/linux.yml`\n- `playbooks/backup/tasks/commit.yml`\n\n## Zentraler Abschlussbericht\n\nAb Ansible-Allgm 0.4.0 und eingerichtetem Jobcontroller zeichnet der Wrapper alle\nsieben Backupteile in dessen SQLite auf. Fehlerhafte Teile verhindern nicht die\nübrigen Sicherungen; der Gesamtaufruf bleibt bei einem Fehler ungleich null.\nAuch fehlende Inventory-Zuordnungen vor dem ersten Play werden als Fehler erfasst.\nDie spätere zentrale Job-Zusammenfassung enthält diese Ansible-Ergebnisse.\nMit den neuen Benachrichtigungseinstellungen kann ein separat zugestellter\nAbschlussbericht über die Route `backup` eingerichtet werden.\n\n`SCRIPT_JOBS_CALLBACK=0` schaltet die zentrale Erfassung für einen Lauf ab, auch für\nFehler vor dem ersten Play. Der Wrapper sendet dann genau eine direkte Abschlussmeldung.\n\nOhne Jobcontroller läuft die Abschlussmeldung über dieselbe Route. Bestehende\nTelegram-Einstellungen und der Backup-TLS-Schalter gelten weiter.\n[Benachrichtigungseinstellungen](../configurations/notifications.md)\nDas Codeupdate allein aktiviert keinen neuen Summary-Zeitplan und ändert keine\nproduktiven Backup-Crons. Ein Pilot sollte zuerst ohne neue Backupstarts die\nbereits gespeicherten Ergebnisse abfragen.",
      "fields": {}
    },
    "en": {
      "title": "Run the full backup wrapper with notifications",
      "description": "# Run a backup with completion notification\n\nRun: `bin/control backup [options]`.\n\nAliases: `backup-full`, `backup`.\n\nFeature: `backup`.\n\nRegistry prerequisites:\n- `lib/control/helpers.sh`\n- `playbooks/backup/run_ansible_backup.sh`\n\n## Assign backup sources\n\nAssign target hosts locally to the inventory groups `bond_monitor_backup_hosts` and `certificate_backup_hosts`. Specify absolute source paths in `bond_monitor_backup_paths` and `certificate_backup_paths`.\n\n## What an archive contains\n\nSource paths are used literally; `$`, `~` and `*` are not expanded. Symlinks are stored as links, so add the link target as a source if you need its content. A source set without any non-empty file fails before transfer. The controller checks the archive again before publishing it and before retention runs. A failed check leaves the storage unchanged.\n\nSSS secrets never belong in a backup. File backups skip:\n\n- `/root/rescue/SSS/ausgaben`, including through a symlinked parent or bind mount\n- copied sets with an SSS `manifest.json` or an `UNVOLLSTAENDIG` marker\n- files up to 1 MiB that contain an SSS1 or SSS2 share as UTF-8 or UTF-16 text, even if wrapped across lines\n\nSkipped entries are listed under `excluded_sss_secrets` in `CONTROLLER-BACKUP.json`. Naming a protected path as a source stops the backup. Sets packed into ZIP, TAR or PDF files and larger files are not detected. The private SSS settings (`/root/sss-config`, `/root/rescue/SSS/config.json`) contain names and contact details and remain in a `/root` backup.\n\nArchives created before this rule may contain SSS output. Check and remove them by hand, and generate a new set if others could read them.\n\n## Retention\n\nEach host and backup type has its own retention with `days`, `weeks` and `months` in `backup_retention`. The newest intact archive always stays. Every run reads all archives of that host and type and verifies their checksums before choosing what to keep. Only archives with a matching manifest and checksum count towards retention or are removed. Archives that are damaged, changed or without data stay in place and appear under `protected`. Foreign folders, links, extra files and invalid manifests are also left alone. `protected` gives the reason for each entry. If the new archive cannot be verified after publication, the run fails and removes nothing.\n\nEach candidate is checked again right before removal. If the storage fails during removal, the run stops cleaning up, reports the folder under `failed` and returns an error. The new archive is already published. Later runs protect a partly removed folder; check and remove it by hand.\n\n[`backup-retention-preview`](backup-retention-preview.md) shows the same decisions without changing the storage. `backup --check` only lists target hosts. Set `backup_retention_enabled: false` in the local settings to keep publishing archives without removing any.\n\nEarlier versions did not recognize their own archives and never removed any. The first run after the update can therefore delete many expired archives. Run the preview, check `backup_retention`, take a snapshot of the storage and test a restore from a separate copy first.\n\n## Restore\n\nThere is no automatic restore. Unpack into a new, empty directory and copy back only what you need. Run this as root on the target host:\n\n```sh\nbackup=/path/to/controller-auto-TIMESTAMP-ID\nsha256sum \"$backup/backup.tar.gz\"\ngrep backup.tar.gz \"$backup/manifest.json\"\nrestore=$(mktemp -d)\ntar -xpzf \"$backup/backup.tar.gz\" -C \"$restore\"\ncat \"$restore/CONTROLLER-BACKUP.json\"\n```\n\nContinue only if both checksums match. Compare the files with the running system, for example with `diff -r`, and back up the current state before overwriting anything. `CONTROLLER-BACKUP.json` is missing from OpenWrt archives; restore those on the router with `sysupgrade -r`. Remove the temporary directory afterwards because it can contain credentials.\n\n## Parameters\n\n## Sources and maintenance\n\n- `bin/control.d/backup.json`\n- `bin/control.d/backup.sh`\n- `playbooks/backup/tasks/linux.yml`\n- `playbooks/backup/tasks/commit.yml`\n\n## Central completion report\n\nFrom Ansible-Allgm 0.4.0, with the job controller configured, the wrapper records all seven backup parts in its SQLite database. A failing part allows other backups to continue, but the wrapper returns nonzero. Missing inventory assignments before the first play also count as failures. The central summary includes these Ansible results. Set the new notification settings and configure the job controller to deliver a separate completion report through the `backup` route.\n\n`SCRIPT_JOBS_CALLBACK=0` turns off central recording for a run, including failures before the first play. The wrapper then sends one direct completion report.\n\nThe standalone controller uses the same `backup` route. Existing Telegram settings and the backup-specific TLS flag carry forward. [Notification settings](../configurations/notifications.md) Updating code alone does not activate a new summary schedule or modify existing backup cron entries. For a pilot, query stored results before starting new backups.",
      "fields": {}
    }
  }
}
```

</details>
