"""Exercise backup orchestration without any real hosts, backups or transports."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]


class BackupSummary(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        script = self.root / 'playbooks/backup/run_ansible_backup.sh'
        script.parent.mkdir(parents=True)
        shutil.copyfile(ROOT / 'playbooks/backup/run_ansible_backup.sh', script)
        self.script = script
        helper = self.root / 'lib/control/helpers.sh'
        helper.parent.mkdir(parents=True)
        helper.write_text('''set -euo pipefail
run_playbook_with_jobs() { echo "captured $*" >> "$TRACE"; ansible-playbook "$@"; }
record_control_failure() { echo "recorded-failure $*" >> "$TRACE"; }
operation_notification_enabled() {
    python3 -c '
import json
import sys
with open("config/script_jobs_controller.json") as config:
    sys.exit(0 if json.load(config).get("notify_operations") is True else 1)
'
}
''')
        fake = self.root / 'bin'
        fake.mkdir()
        (fake / 'ansible-playbook').write_text('''#!/bin/sh
case " $* " in
  *" --list-hosts "*)
    echo "inventory $*" >> "$TRACE"
    case "$1" in
      *"/backup_fstab.yml"|*"/backup_scripte.yaml")
        if [ -n "$MISSING_GROUP" ]; then echo '  hosts (0):'; exit 0; fi ;;
    esac
    case " $* " in
      *" --limit missing "*) echo '  hosts (0):'; exit 0 ;;
    esac
    printf '  hosts (1):\n    fixture\n'
    exit 0 ;;
esac
echo "play $*" >> "$TRACE"
case "$1" in *"/notify.yml") [ -z "$SUMMARY_COPY" ] || cp "${3#*=}" "$SUMMARY_COPY";; esac
case "$1" in *"$FAIL_PLAYBOOK") [ -z "$FAIL_PLAYBOOK" ] || exit 17;; esac
if [ -n "$ANSIBLE_BACKUP_RECEIPT" ] && [ -z "$SKIP_PUBLICATION" ]; then
  echo published >> "$ANSIBLE_BACKUP_RECEIPT"
fi
exit 0
''')
        for file in fake.iterdir():
            file.chmod(0o700)
        self.trace = self.root / 'trace'
        self.env = dict(
            os.environ,
            PATH=str(fake) + os.pathsep + os.environ['PATH'],
            TRACE=str(self.trace),
            MISSING_GROUP='',
            FAIL_PLAYBOOK='',
            SKIP_PUBLICATION='',
        )
        self.env.pop('SCRIPT_JOBS_CALLBACK', None)

    def central(self, notify_operations=False):
        (self.root / 'config').mkdir()
        (self.root / 'config/script_jobs_controller.json').write_text(
            json.dumps(
                {
                    'database': str(self.root / 'controller.db'),
                    'notify_operations': notify_operations,
                }
            )
        )

    def run_cycle(self, *args):
        return subprocess.run(
            ['bash', str(self.script), *(args or ('--limit', 'fixture'))], env=self.env, capture_output=True, text=True
        )

    def test_configured_controller_captures_backups_without_extra_notification(self):
        self.central()
        result = self.run_cycle()
        self.assertEqual(result.returncode, 0, result.stderr)
        trace = self.trace.read_text()
        self.assertEqual(trace.count('captured '), 7)
        self.assertNotIn('notify.yml', trace)
        self.assertIn('--limit fixture', trace)

    def test_modern_controller_queues_one_backup_completion_notification(self):
        self.central(notify_operations=True)
        result = self.run_cycle()
        self.assertEqual(result.returncode, 0, result.stderr)
        trace = self.trace.read_text()
        self.assertEqual(trace.count('captured '), 7)
        self.assertEqual(trace.count('notify.yml'), 1)
        self.assertIn('backup_summary_file=', trace)

    def test_failed_parts_are_captured_and_remaining_parts_still_run(self):
        self.central()
        self.env['FAIL_PLAYBOOK'] = 'backup_scripte.yaml'
        result = self.run_cycle()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(self.trace.read_text().count('captured '), 7)
        self.assertNotIn('notify.yml', self.trace.read_text())

    def test_missing_targets_are_recorded_instead_of_lost_when_no_play_starts(self):
        self.central()
        self.env['MISSING_GROUP'] = 'all_script_hosts'
        result = self.run_cycle()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(self.trace.read_text().count('recorded-failure '), 2)
        self.assertNotIn('notify.yml', self.trace.read_text())

    def test_empty_limit_uses_same_inventory_and_never_runs_the_backups(self):
        self.central()
        result = self.run_cycle('-i', 'alternate.yml', '--limit', 'missing')
        self.assertEqual(result.returncode, 1)
        trace = self.trace.read_text()
        self.assertEqual(trace.count('-i alternate.yml --limit missing --list-hosts'), 7)
        self.assertNotIn('captured ', trace)

    def test_successful_process_without_publication_is_reported_as_failure(self):
        self.central()
        self.env['SKIP_PUBLICATION'] = '1'
        result = self.run_cycle()
        self.assertEqual(result.returncode, 1)
        self.assertIn('Kein veroeffentlichtes Archiv', result.stdout)
        self.assertEqual(self.trace.read_text().count('recorded-failure '), 7)

    def test_check_runs_without_publication_or_notification(self):
        self.central()
        result = self.run_cycle('--check')
        self.assertEqual(result.returncode, 0)
        trace = self.trace.read_text()
        self.assertEqual(trace.count('--list-hosts'), 7)
        self.assertNotIn('play ', trace)
        self.assertNotIn('captured ', trace)
        self.assertNotIn('notify.yml', trace)

    def opt_out(self):
        """Any use of the shared helpers would leave a trace."""
        self.central(notify_operations=True)
        with (self.root / 'lib/control/helpers.sh').open('a') as helper:
            helper.write('echo helper-loaded >> "$TRACE"\n')
        self.env['SCRIPT_JOBS_CALLBACK'] = '0'

    def assert_direct_only(self, trace):
        for central in ('helper-loaded', 'captured ', 'recorded-failure '):
            self.assertNotIn(central, trace)
        self.assertFalse((self.root / 'controller.db').exists())

    def test_explicit_callback_keeps_central_capture(self):
        self.central()
        self.env['SCRIPT_JOBS_CALLBACK'] = '1'
        self.assertEqual(self.run_cycle().returncode, 0)
        trace = self.trace.read_text()
        self.assertEqual((trace.count('captured '), trace.count('notify.yml')), (7, 0))

    def test_callback_opt_out_runs_directly_and_notifies_once(self):
        self.opt_out()
        result = self.run_cycle()
        self.assertEqual(result.returncode, 0, result.stderr)
        trace = self.trace.read_text()
        self.assert_direct_only(trace)
        self.assertEqual(trace.count('play playbooks/backup/backup_'), 7)
        self.assertEqual(trace.count('notify.yml'), 1)

    def test_callback_opt_out_reports_failures_only_in_the_direct_summary(self):
        self.opt_out()
        for variable, value, message, plays in (
            ('MISSING_GROUP', 'all_script_hosts', 'Keine Zielhosts', 5),
            ('FAIL_PLAYBOOK', 'backup_scripte.yaml', 'Fehlgeschlagen (Exit 17)', 7),
            ('SKIP_PUBLICATION', '1', 'Kein veroeffentlichtes Archiv', 7),
        ):
            with self.subTest(variable):
                self.trace.unlink(missing_ok=True)
                summary = self.root / 'summary'
                self.env.update({'SUMMARY_COPY': str(summary), variable: value})
                result = self.run_cycle()
                self.env[variable] = ''
                self.assertEqual(result.returncode, 1, result.stderr)
                trace = self.trace.read_text()
                self.assert_direct_only(trace)
                self.assertEqual(trace.count('play playbooks/backup/backup_'), plays)
                self.assertEqual(trace.count('notify.yml'), 1)
                self.assertIn(message, summary.read_text())
                self.assertIn('FEHLERHAFT', summary.read_text())

    def test_callback_opt_out_preview_stays_read_only(self):
        self.opt_out()
        self.assertEqual(self.run_cycle('--check').returncode, 0)
        trace = self.trace.read_text()
        self.assert_direct_only(trace)
        self.assertEqual(trace.count('--list-hosts'), 7)
        self.assertNotIn('play ', trace)

    def test_legacy_notification_remains_until_controller_setup(self):
        result = self.run_cycle()
        self.assertEqual(result.returncode, 0, result.stderr)
        trace = self.trace.read_text()
        self.assertNotIn('captured ', trace)
        self.assertEqual(trace.count('notify.yml'), 1)


if __name__ == '__main__':
    unittest.main(verbosity=2)
