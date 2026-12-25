"""OpenWrt backup from the installed Homelab add-on through the shared Allgm backup interface.

The controller layout is assembled from an Allgm checkout (ALLGM_ROOT) and this add-on
below mount_prefix playbooks/homelab. Routers, SSH and the mount check are synthetic.
"""

import importlib.util
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest

import yaml

HOMELAB = Path(__file__).resolve().parents[1]
ALLGM = Path(os.environ['ALLGM_ROOT']).resolve() if os.environ.get('ALLGM_ROOT') else None
ANSIBLE = Path(sys.executable).with_name('ansible-playbook')
if os.environ.get('CI') == 'true' and (not ALLGM or not ANSIBLE.is_file()):
    raise RuntimeError('CI must provide ALLGM_ROOT and the paired Ansible interpreter')
MOUNT_PREFIX = 'playbooks/homelab'
SECRET = 'synthetic-wifi-key-4b1d'
PACKAGES = 'base-files - 1.0-r1\nluci - git-26.001\n'
NOTICE_SCOPE = 'Backup openwrt'

FAKE_SSH = """#!{python}
import json, os, subprocess, sys
args = sys.argv[1:]
if '-G' in args:
    config = json.loads(os.environ['FAKE_SSH_CONFIG'])
    host = args[args.index('--') + 1].split('@', 1)[1]
    print(config.get(host, 'port 22\\nidentitiesonly no'))
    sys.exit(0)
with open(os.environ['FAKE_SSH_LOG'], 'a') as log:
    log.write(json.dumps(args) + '\\n')
index = args.index('--')
destination, command = args[index + 1], args[index + 2]
host = destination.split('@', 1)[1]
if host in os.environ.get('FAKE_SSH_UNREACHABLE', '').split(','):
    sys.stderr.write('Host key verification failed.\\n')
    sys.exit(255)
env = dict(os.environ, PATH=os.environ['FAKE_ROUTER_BIN'] + ':/usr/bin:/bin', FAKE_ROUTER=host)
sys.exit(subprocess.run(['sh', '-c', command], env=env).returncode)
"""

FAKE_SYSUPGRADE = """#!{python}
import gzip, io, os, sys, tarfile
assert sys.argv[1] == '-b'
data = ('option key {secret}-' + os.environ['FAKE_ROUTER'] + '\\n').encode()
raw = io.BytesIO()
with tarfile.open(fileobj=raw, mode='w') as archive:
    info = tarfile.TarInfo('etc/config/wireless')
    info.size = len(data)
    archive.addfile(info, io.BytesIO(data))
payload = gzip.compress(raw.getvalue(), mtime=0)
open(sys.argv[2], 'wb').write(payload)
open(os.path.join(os.environ['FAKE_REFERENCE'], os.environ['FAKE_ROUTER'] + '.tar.gz'), 'wb').write(payload)
"""

# Accepts both shared mount-check contracts: Allgm 1.1.12 passes the target as
# arguments, Allgm 1.1.13 and later as JSON on stdin (--target-stdin).
FAKE_CHECKER = """import json, sys
args = sys.argv[1:]
if args[:1] == ['--mount-fd']:
    args = args[2:]
if '--read-only' in args:
    args.remove('--read-only')
if args == ['--target-stdin']:
    target = json.loads(sys.stdin.read())
    sys.exit(0 if target == {{'path': {storage!r}, 'source': 'fixture:/data', 'fstype': 'fixturefs'}} else 1)
sys.exit(0 if args == ['--source=fixture:/data', '--fstype=fixturefs', '--', {storage!r}] else 1)
"""


def executable(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    path.chmod(0o700)


@unittest.skipUnless(ALLGM, 'ALLGM_ROOT must point to the Allgm checkout that provides the shared backup tasks')
@unittest.skipUnless(ANSIBLE.is_file(), 'ansible-playbook from the test interpreter is required')
class OpenWrtAddonBackup(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='openwrt-addon-')
        self.root = Path(self.tmp.name).resolve()
        self.project = self.install(self.root / 'controller')
        self.storage = self.root / 'mount'
        self.storage.mkdir()
        self.rejected = self.root / 'rejected'
        self.rejected.mkdir()
        self.reference = self.root / 'reference'
        self.reference.mkdir()
        self.log = self.root / 'ssh.log'
        python = sys.executable
        executable(self.root / 'bin/ssh', FAKE_SSH.format(python=python))
        executable(self.root / 'router-bin/sysupgrade', FAKE_SYSUPGRADE.format(python=python, secret=SECRET))
        executable(self.root / 'router-bin/opkg', f"#!/bin/sh\nprintf '{PACKAGES.replace(chr(10), chr(92) + 'n')}'\n")
        executable(self.root / 'library/bin/backup-target-check', FAKE_CHECKER.format(storage=str(self.storage)))
        self.elsewhere = self.root / 'elsewhere'
        self.elsewhere.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    @staticmethod
    def install(project):
        """Installed controller: shared Allgm parts plus this add-on below its mount_prefix."""
        shutil.copytree(ALLGM / 'playbooks/backup/tasks', project / 'playbooks/backup/tasks')
        shutil.copytree(ALLGM / 'roles/operation_results', project / 'roles/operation_results')
        (project / 'scripts').mkdir(parents=True)
        shutil.copy2(ALLGM / 'scripts/trusted_source.py', project / 'scripts/trusted_source.py')
        retirement_state = ALLGM / 'scripts/host_retire_state.py'
        if retirement_state.is_file():
            shutil.copy2(retirement_state, project / 'scripts')
        library = Path('artifacts/script-library/lib/python/backup_target.py')
        (project / library.parent).mkdir(parents=True)
        shutil.copy2(ALLGM / library, project / library)
        addon = project / MOUNT_PREFIX / 'playbooks/backup'
        (addon / 'tasks').mkdir(parents=True)
        shutil.copy2(HOMELAB / 'playbooks/backup/backup_openwrt.yml', addon / 'backup_openwrt.yml')
        for path in sorted((HOMELAB / 'playbooks/backup/tasks').glob('openwrt_*.yml')):
            shutil.copy2(path, addon / 'tasks' / path.name)
        return project

    def inventory(self, hosts, features):
        data = {
            'all': {
                'vars': {
                    'features': features,
                    'ansible_connection': 'local',
                    'ansible_python_interpreter': sys.executable,
                    'backup_controller_library_root': str(self.root / 'library'),
                    'backup_root': str(self.storage),
                    'backup_target_source': 'fixture:/data',
                    'backup_target_fstype': 'fixturefs',
                },
                'children': {'openwrt_router': {'hosts': hosts}},
            }
        }
        path = self.root / 'inventory.json'
        path.write_text(json.dumps(data))
        return path

    def run_playbook(self, hosts, *extra, project_root=True, unreachable=(), features=None, ssh_config=None):
        notice = self.root / 'notice.txt'
        notice.write_text('')
        env = dict(
            os.environ,
            PATH=f'{self.root / "bin"}:{Path(sys.executable).parent}:{os.defpath}',
            ANSIBLE_CALLBACK_PLUGINS=str(ALLGM / 'tools/callbacks'),
            ANSIBLE_CALLBACKS_ENABLED='script_job_results',
            ALLGM_OPERATION_NOTICE_FILE=str(notice),
            SCRIPT_JOBS_CALLBACK='0',
            ANSIBLE_ROLES_PATH=str(self.project / 'roles'),
            ANSIBLE_LOCAL_TEMP=str(self.root / 'local-tmp'),
            TMPDIR=str(self.root),
            FAKE_SSH_LOG=str(self.log),
            FAKE_SSH_UNREACHABLE=','.join(unreachable),
            FAKE_SSH_CONFIG=json.dumps(ssh_config or {}),
            FAKE_ROUTER_BIN=str(self.root / 'router-bin'),
            FAKE_REFERENCE=str(self.reference),
        )
        env.pop('ANSIBLE_CONFIG', None)
        env.pop('CONTROL_PROJECT_ROOT', None)
        if project_root is True:
            env['ANSIBLE_PROJECT_ROOT'] = str(self.project)
        elif project_root:
            env['ANSIBLE_PROJECT_ROOT'] = str(project_root)
        else:
            env.pop('ANSIBLE_PROJECT_ROOT', None)
        playbook = self.project / MOUNT_PREFIX / 'playbooks/backup/backup_openwrt.yml'
        result = subprocess.run(
            [
                str(ANSIBLE),
                '-i',
                str(self.inventory(hosts, features or {'openwrt_backup': True})),
                str(playbook),
                '--limit',
                'openwrt_router',
                *extra,
            ],
            cwd=self.elsewhere,
            env=env,
            capture_output=True,
            text=True,
            timeout=180,
        )
        return result, notice.read_text()

    def ssh_calls(self):
        return [json.loads(line) for line in self.log.read_text().splitlines()] if self.log.exists() else []

    def bundles(self, host):
        return sorted((self.storage / 'Confbackups/openwrt/autobackup' / host).glob('controller-auto-*'))

    def test_retention_preview_does_not_contact_router_or_write_backups(self):
        result, _ = self.run_playbook({'router-ok': {}}, '-e', '{"backup_retention_preview":true}')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('"preview": true', result.stdout)
        self.assertEqual(self.ssh_calls(), [])
        self.assertEqual(list(self.storage.iterdir()), [])

    def test_independent_routers_publish_archive_and_packages_and_failures_are_reported(self):
        hosts = {
            'router-ok': {},
            'router-ok2': {'ansible_host': '192.0.2.12', 'ansible_user': 'backup'},
            'router-down': {},
            'router-port': {'ansible_port': 2222},
            'router-mount': {'backup_root': str(self.rejected)},
        }
        result, notice = self.run_playbook(hosts, unreachable=('router-down',))
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, 2, output)
        self.assertNotIn(SECRET, output + notice)
        self.assertIn(f'router-down: {NOTICE_SCOPE}: Read the OpenWrt archive and package list', notice)
        self.assertIn(f'router-port: {NOTICE_SCOPE}: Read the OpenWrt archive and package list', notice)
        self.assertIn(f'router-mount: {NOTICE_SCOPE}: Verify the exact writable backup mount', notice)
        for host, reference in (('router-ok', 'router-ok'), ('router-ok2', '192.0.2.12')):
            (bundle,) = self.bundles(host)
            self.assertEqual(
                sorted(path.name for path in bundle.iterdir()), ['backup.tar.gz', 'manifest.json', 'packages.txt']
            )
            self.assertEqual((bundle / 'packages.txt').read_text(), PACKAGES)
            self.assertEqual(
                (bundle / 'backup.tar.gz').read_bytes(), (self.reference / f'{reference}.tar.gz').read_bytes()
            )
            with tarfile.open(bundle / 'backup.tar.gz') as archive:
                self.assertEqual(archive.getnames(), ['etc/config/wireless'])
            manifest = json.loads((bundle / 'manifest.json').read_text())
            self.assertEqual((manifest['host'], manifest['kind']), (host, 'openwrt'))
            self.assertEqual((bundle / 'backup.tar.gz').stat().st_mode & 0o777, 0o600)
        for host in ('router-down', 'router-port', 'router-mount'):
            self.assertEqual(self.bundles(host), [])
        self.assertEqual(list(self.rejected.iterdir()), [])
        destinations = {call[call.index('--') + 1] for call in self.ssh_calls()}
        self.assertEqual(destinations, {'root@router-ok', 'backup@192.0.2.12', 'root@router-down'})
        for call in self.ssh_calls():
            self.assertTrue({'-oBatchMode=yes', '-oStrictHostKeyChecking=yes', '-oControlPath=none'} <= set(call))
            self.assertNotIn('-p', call)
        self.assertEqual(list(self.root.glob('controller-stage-*')), [])

    def test_inventory_port_and_identity_use_matching_openssh_configuration(self):
        key = self.root / 'router identity'
        hosts = {
            'router-ok': {'ansible_port': 2222, 'ansible_ssh_private_key_file': str(key)},
            'router-key-mismatch': {'ansible_port': 2222, 'ansible_ssh_private_key_file': str(key)},
            'router-unsafe': {'ansible_ssh_common_args': '-oStrictHostKeyChecking=no'},
        }
        config = {
            'router-ok': f'port 2222\nidentityfile {key}\nidentitiesonly yes\n',
            'router-key-mismatch': 'port 2222\nidentityfile /different\nidentitiesonly yes\n',
        }
        result, notice = self.run_playbook(hosts, ssh_config=config)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn('router-unsafe: Backup openwrt: Reject Ansible-specific SSH arguments', notice)
        self.assertIn('router-key-mismatch: Backup openwrt: Read the OpenWrt archive', notice)
        self.assertEqual(len(self.bundles('router-ok')), 1)
        for call in self.ssh_calls():
            self.assertIn('-oStrictHostKeyChecking=yes', call)
            self.assertNotIn('-i', call)
            self.assertNotIn('-p', call)
            self.assertEqual(call[call.index('--') + 1], 'root@router-ok')

    def test_addon_backup_feature_is_independent_of_allgm_backup(self):
        result, notice = self.run_playbook({'router-ok': {}}, features={'backup': True, 'openwrt_backup': False})
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual((self.ssh_calls(), notice), ([], ''))
        result, _ = self.run_playbook({'router-ok': {}}, features={'backup': False, 'openwrt_backup': True})
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(len(self.bundles('router-ok')), 1)

    def test_project_root_is_derived_from_the_installed_location_without_environment(self):
        result, _ = self.run_playbook({'router-ok': {}}, project_root=False)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(len(self.bundles('router-ok')), 1)

    def test_layout_mismatch_stops_before_any_router_or_storage_access(self):
        other = self.install(self.root / 'other-controller')
        (other / 'roles/operation_results').rename(other / 'roles/unrelated')
        for project_root in (other, self.root / 'missing'):
            with self.subTest(project_root=project_root.name):
                result, _ = self.run_playbook({'router-ok': {}}, project_root=project_root)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('installed Homelab add-on', result.stdout + result.stderr)
                self.assertEqual(self.ssh_calls(), [])
                self.assertEqual(list(self.storage.iterdir()), [])

    def test_check_mode_contacts_no_router_and_writes_nothing(self):
        result, notice = self.run_playbook({'router-ok': {}}, '--check')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual((self.ssh_calls(), notice), ([], ''))
        self.assertEqual(list(self.storage.iterdir()), [])

    def test_addon_ships_only_openwrt_specific_tasks(self):
        tasks = sorted(path.name for path in (HOMELAB / 'playbooks/backup/tasks').glob('openwrt*'))
        self.assertEqual(tasks, ['openwrt_collect.yml', 'openwrt_router.yml'])
        text = ''.join(
            (HOMELAB / 'playbooks/backup' / name).read_text()
            for name in ('backup_openwrt.yml', 'tasks/openwrt_router.yml', 'tasks/openwrt_collect.yml')
        )
        # Generic backup steps come only from the controller; no own mount marker or fixed directory.
        generic = r'include_tasks:\s*[\'"]?tasks/(load_defaults|preflight|commit|linux|preview)'
        self.assertIsNone(re.search(generic, text))
        for local in ('.mount_ok', 'chdir', '/root/ansible', 'backup-target-check'):
            self.assertNotIn(local, text)


@unittest.skipUnless(ALLGM, 'ALLGM_ROOT must point to the Allgm checkout that provides controller_schedules.py')
class OpenWrtRebootSchedule(unittest.TestCase):
    def setUp(self):
        spec = importlib.util.spec_from_file_location('controller_schedules', ALLGM / 'scripts/controller_schedules.py')
        self.schedules = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.schedules)
        example = HOMELAB / 'examples/homelab/openwrt-reboot.schedule.example.yml'
        (self.entry,) = yaml.safe_load(example.read_text())['controller_schedules']
        self.registry = (
            {'openwrt-reboot': {'schedule_policy': 'approval'}},
            {},
            {'bin/control.d/openwrt-reboot.json': 'Homelab'},
        )

    def normalize(self, entry):
        return self.schedules.normalize(
            entry, '/opt/controller', '/var/lib/script-jobs/jobs.sqlite3', '/usr/bin/python3', self.registry
        )

    def test_example_is_an_approval_reminder_for_the_last_sunday_at_four(self):
        self.assertEqual(self.entry['mode'], 'approval')
        self.assertEqual(self.entry['cron'], {'minute': '0', 'hour': '4', 'weekday': '0', 'month_week': 'last'})
        self.assertEqual(set(self.entry['approval']), {'target', 'reason', 'interruption', 'manual_steps'})
        item = json.dumps(self.normalize(dict(self.entry)))
        self.assertIn('--remind', item)
        self.assertNotIn('/opt/controller/bin/control', item)

    def test_the_restart_is_never_scheduled_automatically(self):
        entry = {key: value for key, value in self.entry.items() if key != 'approval'}
        entry['mode'] = 'automatic'
        with self.assertRaises(self.schedules.EntryError):
            self.normalize(entry)


if __name__ == '__main__':
    unittest.main()
