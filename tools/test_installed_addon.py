"""Exercise the real Allgm installer and installed entry points on synthetic targets."""

import hashlib
import base64
import json
import os
from pathlib import Path
import pwd
import re
import subprocess
import sqlite3
import sys
import tempfile
import unittest

import yaml

SOURCE = Path(__file__).resolve().parents[1]
NAME = 'Homelab-Addon'
MOUNT = 'playbooks/homelab'
URL = 'https://github.com/v4z00/Ansible-Homelab.git'
AUTOMATIC = {
    'openwrt-backup',
    'openwrt-config-diff',
    'openwrt-dns',
    'openwrt-health',
    'openwrt-package-diff',
    'openwrt-wan',
    'truenas-routing',
}
APPROVAL = {
    'openwrt-channel',
    'openwrt-clients',
    'openwrt-gui-off',
    'openwrt-gui-on',
    'openwrt-mac-vlans',
    'openwrt-reboot',
    'zsh',
}


def run(command, *, env=None, data=None, cwd=None):
    return subprocess.run(command, env=env, input=data, capture_output=True, text=True, timeout=180, cwd=cwd)


class InstalledAddon(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not os.environ.get('ALLGM_ROOT'):
            raise RuntimeError('ALLGM_ROOT is required to exercise the real Allgm installer')
        cls.allgm = Path(os.environ['ALLGM_ROOT']).resolve()
        cls.temp = tempfile.TemporaryDirectory(prefix='installed-homelab-')
        cls.addClassCleanup(cls.temp.cleanup)
        cls.work = Path(cls.temp.name).resolve()
        cls.base, cls.pair = cls.work / 'base', cls.work / 'pair'
        cls.base_env = dict(os.environ, ANSIBLE_HOME=str(cls.work / 'ansible'))
        cls.base_env.pop('ANSIBLE_CONFIG', None)
        cls.base_env.pop('ANSIBLE_VERIFIED_RELEASES', None)
        cls.installer = [
            sys.executable,
            str(cls.allgm / 'tools/install_controller.py'),
            '--unverified-local-checkout',
            '--lang',
            'en',
        ]
        cls.addon = ['--addon', str(SOURCE), '--addon-url', f'{NAME}={URL}']
        for root, addon in ((cls.base, []), (cls.pair, cls.addon)):
            result = run([*cls.installer, '--skip-runtime', '--target', str(root), *addon], env=cls.base_env)
            if result.returncode:
                raise RuntimeError(result.stdout + result.stderr)

    def setUp(self):
        self.settings = self.pair / 'group_vars/all/settings.yml'
        original = self.settings.read_bytes()
        self.addCleanup(self.settings.write_bytes, original)
        self.env = dict(self.base_env)

    def control(self, root, *arguments, status=0):
        result = run([str(root / 'bin/control'), *arguments], env=self.env, cwd=self.work)
        if status is not None:
            self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        return result

    def enable(self, **features):
        data = yaml.safe_load(self.settings.read_text())
        data.setdefault('features', {}).update(features)
        self.settings.write_text(yaml.safe_dump(data))

    def test_exact_exports_own_mount_and_no_base_replacements(self):
        before = json.loads((self.base / '.controller-install.json').read_text())
        after = json.loads((self.pair / '.controller-install.json').read_text())
        self.assertEqual(set(before['modules']), {'Allgm'})
        self.assertEqual(after['modules'][NAME]['kind'], 'addon')
        module = json.loads((SOURCE / 'controller-addon.json').read_text())
        self.assertEqual(module['replaces'], [])
        self.assertEqual(module['requires_controller'], '1.1.12')
        self.assertFalse((SOURCE / 'controller-overlay.json').exists())
        for path, digest in before['files'].items():
            self.assertEqual(after['files'][path], digest, path)
            self.assertEqual(after['owners'][path], 'Allgm', path)
        owned = {path for path, owner in after['owners'].items() if owner == NAME}
        self.assertEqual(
            owned - {path for path in owned if path.startswith(f'{MOUNT}/')},
            {*module['exports'].values(), f'scripts/addon_extensions/{NAME}.json'},
        )
        self.assertEqual(
            {path for path in owned if '/playbooks/backup/' in path},
            {
                f'{MOUNT}/playbooks/backup/backup_openwrt.yml',
                f'{MOUNT}/playbooks/backup/tasks/openwrt_collect.yml',
                f'{MOUNT}/playbooks/backup/tasks/openwrt_router.yml',
            },
        )
        self.assertNotIn('openwrt-backup', self.control(self.base, 'help-all').stdout)
        self.assertIn('openwrt-backup', self.control(self.pair, 'help-all').stdout)
        for path in owned:
            if not path.startswith('descriptions/commands/'):
                continue
            match = re.search(r'^```json\n(.*?)\n```', (self.pair / path).read_text(), re.M | re.S)
            if match:
                doc = json.loads(match[1])
                self.assertEqual(set(doc['sources']), set(doc['source_hashes']), path)
                for source, digest in doc['source_hashes'].items():
                    self.assertEqual(hashlib.sha256((self.pair / source).read_bytes()).hexdigest(), digest, source)

    def test_installed_settings_hooks_menu_and_update_preview(self):
        helper = [sys.executable, str(self.pair / 'scripts/addon_extensions.py')]
        module = json.loads((SOURCE / 'controller-addon.json').read_text())
        for kind in ('dns', 'wan', 'menu'):
            result = run([*helper, kind], env=self.env)
            self.assertEqual(result.returncode, 0, result.stderr)
            entries = (
                [f'{item["command"]}\t{item["label"]}' for item in module['menu_entries']]
                if kind == 'menu'
                else module['check_hooks'][kind]
            )
            self.assertEqual(result.stdout.splitlines(), entries)
        result = self.control(self.pair, 'update-check', '--check', '--offline', '--json', status=None)
        audit = json.loads(result.stdout)
        self.assertIn('Homelab-Addon', result.stdout)
        self.assertIn('truenas_hostname', result.stdout)
        self.assertFalse(audit['network_accessed'])
        self.assertFalse(audit['registry']['issues'])
        before = (self.pair / '.controller-install.json').read_bytes()
        result = run([*self.installer, '--update', '--target', str(self.pair), *self.addon], env=self.env)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('--update --apply', result.stdout)
        self.assertEqual((self.pair / '.controller-install.json').read_bytes(), before)

    def test_policies_for_every_command_and_wifi_reboot_alias(self):
        self.enable(openwrt=True, openwrt_backup=True, openwrt_mac_vlans=True, truenas=True, zsh=True, schedules=True)
        commands = {
            entry['name']: entry
            for path in (SOURCE / 'bin/control.d').glob('*.json')
            for entry in json.loads(path.read_text())['commands']
        }
        self.assertEqual(set(commands), AUTOMATIC | APPROVAL)
        cron = {'minute': '0', 'hour': '4', 'weekday': '0', 'month_week': 'last'}
        approval = dict(target='Fixture AP', reason='Maintenance', interruption='Two minutes', manual_steps='Unlock')
        for name in sorted(set(commands) | {'wifi-reboot'}):
            with self.subTest(command=name):
                user = pwd.getpwuid(os.geteuid()).pw_name
                entries = [{'name': 'timed', 'command': name, 'cron': cron, 'user': user}]
                arguments = [
                    sys.executable,
                    str(self.pair / 'scripts/controller_schedules.py'),
                    '--root',
                    str(self.pair),
                    '--python',
                    sys.executable,
                    '--database',
                    str(self.work / 'jobs.sqlite3'),
                ]
                rendered = run(arguments, data=json.dumps(entries), env=self.env)
                self.assertEqual(rendered.returncode, 0, rendered.stderr)
                result = json.loads(rendered.stdout)
                if name in AUTOMATIC:
                    self.assertEqual(result['failed'], [])
                    self.assertIn('bin/control', result['present'][0]['command_line'])
                else:
                    self.assertEqual(result['failed'], [])
                    (default,) = result['present']
                    self.assertIn('--remind', default['command_line'])
                    self.assertIn('target', json.loads(base64.b64decode(default['approval_payload'])))
                    entries[0].update(mode='approval', approval=approval)
                    rendered = run(arguments, data=json.dumps(entries), env=self.env)
                    self.assertEqual(rendered.returncode, 0, rendered.stderr)
                    result = json.loads(rendered.stdout)
                    self.assertEqual(result['failed'], [])
                    (item,) = result['present']
                    self.assertIn('--remind', item['command_line'])
                    self.assertNotIn('bin/control ', item['command_line'])
                    if name == 'wifi-reboot':
                        request = Path(item['approval_file'])
                        request.parent.mkdir(mode=0o700, exist_ok=True)
                        request.write_bytes(base64.b64decode(item['approval_payload']))
                        request.chmod(0o600)
                        database = self.work / 'jobs.sqlite3'
                        reminder = run(
                            [
                                sys.executable,
                                str(self.pair / 'scripts/controller_schedules.py'),
                                '--remind',
                                str(request),
                                '--job',
                                'controller.timed',
                                '--database',
                                str(database),
                            ],
                            env=self.env,
                        )
                        self.assertEqual(reminder.returncode, 0, reminder.stderr)
                        with sqlite3.connect(database) as db:
                            (status, summary) = db.execute(
                                "SELECT status,summary FROM runs WHERE job='controller.timed'"
                            ).fetchone()
                        self.assertEqual(status, 'warning')
                        self.assertIn('openwrt-reboot', summary)
                        self.assertIn('nichts ausgeführt', summary)
                        for value in approval.values():
                            self.assertIn(value, summary)

    def test_explicit_monthly_cron_calls_only_stub_and_keeps_legacy_router_limit(self):
        self.enable(openwrt=True, schedules=True)
        with tempfile.TemporaryDirectory(dir=self.work) as directory:
            fixture = Path(directory)
            calls = fixture / 'calls.log'
            ansible = fixture / 'ansible-playbook'
            ansible.write_text(
                '#!/bin/sh\n'
                'case "$*" in *--list-hosts*) '
                'printf "  play #1 (fixture):\\n    hosts (2):\\n      ap-a\\n      ap-admin\\n"; exit 0;; esac\n'
                'case "$1" in */openwrt_reboot.yml) printf "%s\\n" "$*" >> "$CALLS";; esac\n'
            )
            ansible.chmod(0o700)
            tmux = fixture / 'tmux'
            tmux.write_text(
                '#!/bin/sh\nset -eu\n'
                'test "$1" = new-session || exit 1\n'
                'while test "$1" != /bin/bash; do shift; done\n'
                'test "$2" = "$FIXTURE_WORKER"\n'
                '"$@" >/dev/null\n'
                'printf "%%fixture\\n"\n'
            )
            tmux.chmod(0o700)
            (fixture / 'sitecustomize.py').write_text(
                'import datetime, os\n'
                'class Clock(datetime.datetime):\n'
                ' @classmethod\n'
                ' def now(cls, tz=None):\n'
                '  return cls.combine(datetime.date.fromisoformat(os.environ["FIXTURE_DAY"]), datetime.time(4), '
                'tzinfo=tz or datetime.UTC)\n'
                'datetime.datetime = Clock\n'
            )
            self.env.update(
                PATH=f'{fixture}:{Path(sys.executable).parent}:/usr/bin:/bin',
                PYTHONPATH=str(fixture),
                CALLS=str(calls),
                FIXTURE_WORKER=str(self.pair / MOUNT / 'playbooks/network/openwrt/openwrt_reboot_worker.sh'),
                FIXTURE_DAY='2026-12-27',
            )
            render = [
                sys.executable,
                str(self.pair / 'scripts/controller_schedules.py'),
                '--root',
                str(self.pair),
                '--python',
                sys.executable,
                '--database',
                str(fixture / 'jobs.sqlite3'),
            ]
            for name in ('openwrt-reboot', 'wifi-reboot'):
                with self.subTest(command=name):
                    entry = {
                        'name': 'monthly',
                        'command': name,
                        'mode': 'automatic',
                        'user': pwd.getpwuid(os.geteuid()).pw_name,
                        'cron': {'minute': '0', 'hour': '4', 'weekday': '0', 'month_week': 'last'},
                    }
                    plan = run(render, data=json.dumps([entry]), env=self.env)
                    self.assertEqual(plan.returncode, 0, plan.stderr)
                    (item,) = json.loads(plan.stdout)['present']
                    invocation = ['/bin/sh', '-c', item['command_line']]
                    skipped = run(invocation, env=dict(self.env, FIXTURE_DAY='2026-12-20'))
                    self.assertEqual(skipped.returncode, 0, skipped.stderr)
                    self.assertFalse(calls.exists())
                    executed = run(invocation, env=self.env)
                    logs = ''.join(path.read_text() for path in (fixture / 'logs').glob('*.log'))
                    self.assertEqual(executed.returncode, 0, executed.stdout + executed.stderr + logs)
                    (recorded,) = calls.read_text().splitlines()
                    self.assertIn('--limit openwrt_router', recorded)
                    self.assertIn('-e openwrt_reboot_approved=true', recorded)
                    calls.unlink()
                    self.control(self.pair, name, '--limit', 'ap-a', status=2)
                    self.assertFalse(calls.exists())

    def test_real_ansible_loads_the_installed_playbooks_and_roles(self):
        self.enable(openwrt=True, openwrt_backup=True, openwrt_mac_vlans=True, truenas=True, zsh=True)
        inventory = self.work / 'syntax-inventory.yml'
        inventory.write_text(
            'all:\n  vars: {ansible_connection: local}\n  children:\n'
            '    openwrt_router: {hosts: {ap: {}}}\n    all_linux_systems: {hosts: {ap: {}}}\n'
        )
        for name in (
            'openwrt-backup',
            'openwrt-health',
            'openwrt-reboot',
            'openwrt-mac-vlans',
            'truenas-routing',
            'zsh',
        ):
            with self.subTest(command=name):
                result = self.control(self.pair, name, '-i', str(inventory), '--limit', 'ap', '--syntax-check')
                self.assertIn('playbook:', result.stdout)

    def test_linux_and_openwrt_backups_render_as_separate_jobs_at_2300(self):
        cron = {'minute': '0', 'hour': '23', 'weekday': '*'}
        schedules = [
            {'name': 'linux-backup', 'command': 'backup', 'args': ['--limit', 'linux_backup_hosts'], 'cron': cron},
            {
                'name': 'openwrt-backup',
                'command': 'openwrt-backup',
                'args': ['--limit', 'openwrt_router'],
                'cron': cron,
            },
        ]
        database = self.work / 'backup-window.sqlite3'
        rendered = run(
            [
                sys.executable,
                str(self.pair / 'scripts/controller_schedules.py'),
                '--root',
                str(self.pair),
                '--python',
                sys.executable,
                '--database',
                str(database),
            ],
            env=self.env,
            data=json.dumps(schedules),
        )
        self.assertEqual(rendered.returncode, 0, rendered.stderr)
        result = json.loads(rendered.stdout)
        self.assertEqual(result['failed'], [])
        self.assertEqual(len(result['present']), 2)
        for schedule, item in zip(schedules, result['present'], strict=True):
            self.assertEqual(item['name'], 'controller:' + schedule['name'])
            self.assertEqual(item['cron']['hour'], '23')
            self.assertEqual(item['cron']['minute'], '0')
            self.assertIn(' -- ' + ' '.join([schedule['command'], *schedule['args']]) + ' ', item['command_line'])
        self.assertFalse(database.exists())

    def test_installed_handlers_use_expected_paths_status_and_common_notifications(self):
        with tempfile.TemporaryDirectory(dir=self.work) as name:
            fixture = Path(name)
            fake = fixture / 'ansible-playbook'
            fake.write_text(
                '#!/bin/sh\n'
                'printf "%s|%s|%s\\n" "$ANSIBLE_PROJECT_ROOT" "$ANSIBLE_ROLES_PATH" "$*" >> "$CALLS"\n'
                'case "$*" in *--list-hosts*) '
                'printf "  play #1 (fixture):\\n    hosts (1):\\n      ap\\n"; exit 0;; esac\n'
                'case "$1" in *check-dns.yml) exit "${CORE_DNS_STATUS:-0}";; *check_dns.yml) exit 3;; esac\n'
            )
            fake.chmod(0o700)
            calls = fixture / 'calls'
            self.env.update(PATH=f'{fixture}:{self.env["PATH"]}', CALLS=str(calls))
            self.control(self.pair, 'openwrt-backup', '--limit', 'ap')
            self.assertFalse(calls.exists(), 'disabled backup should skip')
            self.enable(openwrt_backup=True, openwrt=True, truenas=True, zsh=True)
            self.control(self.pair, 'openwrt-backup', '--limit', 'ap', '--retention-preview')
            preview = calls.read_text()
            self.assertIn('{"backup_retention_preview":true}', preview)
            self.assertNotIn('playbooks/maintenance/notify.yml', preview)
            calls.unlink()
            self.control(self.pair, 'openwrt-backup', '--limit', 'ap')
            self.control(self.pair, 'truenas-routing', '--limit', 'ap', '--check')
            self.control(self.pair, 'zsh', '--limit', 'ap', '--check')
            self.control(self.pair, 'dns-check', '--limit', 'ap', status=3)
            self.control(self.pair, 'wan-check', '--limit', 'ap')
            self.env['CORE_DNS_STATUS'] = '6'
            self.control(self.pair, 'dns-check', '--limit', 'ap', status=6)
            self.control(self.pair, 'wifi-reboot', '--limit', 'ap', status=2)
            lines = calls.read_text()
            self.assertIn(f'{self.pair}|{self.pair}/{MOUNT}/roles:{self.pair}/roles', lines)
            self.assertIn(f'{MOUNT}/playbooks/backup/backup_openwrt.yml', lines)
            self.assertIn(f'{MOUNT}/playbooks/storage/truenas/configure_routing.yml', lines)
            self.assertIn(f'{MOUNT}/playbooks/zsh.yml', lines)
            self.assertEqual(lines.count(f'{MOUNT}/playbooks/network/openwrt/check_dns.yml'), 2)
            self.assertIn(f'{MOUNT}/playbooks/network/openwrt/check_wan.yml', lines)
            self.assertIn('playbooks/maintenance/notify.yml', lines)
            self.assertNotIn('openwrt_reboot.yml', lines)


SENTINEL = 'SYNTHETIC-HOMELAB-SENTINEL-7e2a'
FAKE_SSH = """#!{python}
import json, os, subprocess, sys
args = sys.argv[1:]
if '-G' in args:
    print(os.environ['FAKE_SSH_CONFIG'])
    sys.exit(0)
with open(os.environ['FAKE_SSH_LOG'], 'a') as log:
    log.write(json.dumps(args) + '\\n')
parent = subprocess.run(['ps', '-o', 'args=', '-p', str(os.getppid())], capture_output=True, text=True).stdout
with open(os.environ['FAKE_SSH_PARENT'], 'a') as log:
    log.write(parent)
destination, command = args[args.index('--') + 1], args[args.index('--') + 2]
if destination.endswith('@ap-down'):
    sys.stderr.write('Host key verification failed.\\n')
    sys.exit(255)
env = dict(os.environ, PATH=os.environ['FAKE_ROUTER_BIN'] + ':/usr/bin:/bin')
sys.exit(subprocess.run(['sh', '-c', command], env=env).returncode)
"""
FAKE_SYSUPGRADE = """#!{python}
import gzip, io, sys, tarfile
data = b'option key synthetic\\n'
raw = io.BytesIO()
with tarfile.open(fileobj=raw, mode='w') as archive:
    info = tarfile.TarInfo('etc/config/wireless')
    info.size = len(data)
    archive.addfile(info, io.BytesIO(data))
open(sys.argv[2], 'wb').write(gzip.compress(raw.getvalue(), mtime=0))
"""
# Accepts the Allgm 1.1.12 argument contract and the 1.1.13 stdin contract.
FAKE_CHECKER = """import json, os, sys
from pathlib import Path
base = Path(__file__).resolve().parents[2]
args = sys.argv[1:]
with open(base / 'checker-argv.jsonl', 'a') as log:
    log.write(json.dumps(args) + '\\n')
if args[:1] == ['--mount-fd']:
    args = args[2:]
args = [arg for arg in args if arg != '--read-only']
expected = json.loads((base / 'expected-target.json').read_text())
if (base / 'fail-mount').exists():
    sys.exit(1)
if args == ['--target-stdin']:
    sys.exit(0 if json.loads(sys.stdin.read()) == expected else 1)
legacy = ['--source=' + expected['source'], '--fstype=' + expected['fstype'], '--', expected['path']]
sys.exit(0 if args == legacy else 1)
"""


def allgm_version(root):
    return tuple(int(part) for part in (root / 'VERSION.txt').read_text().strip().split('.')[:3])


class InstalledOpenWrtBackupPrivacy(unittest.TestCase):
    """bin/control openwrt-backup in a really installed pair with synthetic sentinels.

    Mount path, SMB source, private controller settings and the router SSH
    configuration contain a sentinel that must not appear in stdout, stderr,
    controller logs, the Script Jobs database or the mount checker arguments.
    """

    @classmethod
    def setUpClass(cls):
        if not os.environ.get('ALLGM_ROOT'):
            raise RuntimeError('ALLGM_ROOT is required to exercise the real Allgm installer')
        cls.allgm = Path(os.environ['ALLGM_ROOT']).resolve()
        # Allgm 1.1.12 still passed the mount target in arguments and printed the archive path.
        cls.private = allgm_version(cls.allgm) >= (1, 1, 13)
        cls.ansible = Path(sys.executable).with_name('ansible-playbook')
        if not cls.ansible.is_file():
            raise unittest.SkipTest('ansible-playbook from the test interpreter is required')

    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='installed-openwrt-')
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name).resolve()
        self.root = self.work / 'controller'
        env = dict(os.environ, ANSIBLE_HOME=str(self.work / 'ansible'))
        env.pop('ANSIBLE_CONFIG', None)
        installer = [
            sys.executable,
            str(self.allgm / 'tools/install_controller.py'),
            '--unverified-local-checkout',
            '--lang',
            'en',
            '--skip-runtime',
            '--target',
            str(self.root),
            '--addon',
            str(SOURCE),
            '--addon-url',
            f'{NAME}={URL}',
        ]
        result = run(installer, env=env)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        python = sys.executable
        self.storage = self.work / f'mnt-{SENTINEL}'
        self.storage.mkdir()
        self.source = f'//nas.example.invalid/{SENTINEL}'
        self.identity = self.work / f'ssh-{SENTINEL}/id_router'
        self.identity.parent.mkdir()
        (self.work / 'expected-target.json').write_text(
            json.dumps({'path': str(self.storage), 'source': self.source, 'fstype': 'cifs'})
        )
        for path, text in (
            (self.work / 'bin/ssh', FAKE_SSH.format(python=python)),
            (self.work / 'router-bin/sysupgrade', FAKE_SYSUPGRADE.format(python=python)),
            (self.work / 'router-bin/opkg', "#!/bin/sh\nprintf 'base-files - 1.0-r1\\n'\n"),
            (self.work / 'library/bin/backup-target-check', FAKE_CHECKER),
        ):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
            path.chmod(0o700)
        settings = self.root / 'group_vars/all/settings.yml'
        data = yaml.safe_load(settings.read_text())
        data.setdefault('features', {})['openwrt_backup'] = True
        private = {
            'backup_root': str(self.storage),
            'backup_target_source': self.source,
            'backup_target_fstype': 'cifs',
        }
        if self.private:
            # Private additive controller settings (Allgm 1.1.13 and later).
            local = self.root / '.local/controller-settings.yml'
            local.parent.mkdir(mode=0o700, exist_ok=True)
            local.write_text(yaml.safe_dump({'schema': 1, 'settings': private}))
            local.chmod(0o600)
        else:
            data.update(private)
        settings.write_text(yaml.safe_dump(data))
        router = {
            'ansible_connection': 'local',
            'ansible_python_interpreter': python,
            'ansible_port': 2222,
            'ansible_ssh_private_key_file': str(self.identity),
            'backup_controller_library_root': str(self.work / 'library'),
        }
        inventory = {'all': {'children': {'openwrt_router': {'hosts': {'ap-ok': router, 'ap-down': router}}}}}
        (self.root / 'inventory/20_openwrt.yml').write_text(json.dumps(inventory))
        self.database = self.work / 'jobs.sqlite3'
        (self.root / 'config/script_jobs_controller.json').write_text(
            json.dumps({'database': str(self.database), 'notify_operations': False})
        )
        self.env = dict(
            env,
            PATH=f'{self.work / "bin"}:{Path(sys.executable).parent}:/usr/bin:/bin:/usr/sbin:/sbin',
            HOME=str(self.work),
            TMPDIR=str(self.work),
            FAKE_SSH_LOG=str(self.work / 'ssh.jsonl'),
            FAKE_SSH_PARENT=str(self.work / 'ssh-parent.txt'),
            FAKE_SSH_CONFIG=f'port 2222\nidentityfile {self.identity}\nidentitiesonly yes',
            FAKE_ROUTER_BIN=str(self.work / 'router-bin'),
        )
        self.outputs = []

    def control(self, *arguments):
        result = run([str(self.root / 'bin/control'), *arguments], env=self.env, cwd=self.work)
        self.outputs.append(result.stdout + result.stderr)
        return result

    def bundles(self, host):
        return sorted((self.storage / 'Confbackups/openwrt/autobackup' / host).glob('controller-auto-*'))

    def collected(self):
        texts = list(self.outputs)
        texts += [path.read_text(errors='replace') for path in sorted((self.root / 'logs').glob('*.log'))]
        if self.database.exists():
            texts.append(self.database.read_bytes().decode('utf-8', 'replace'))
        for name in ('checker-argv.jsonl', 'ssh.jsonl'):
            if (self.work / name).exists():
                texts.append((self.work / name).read_text())
        return texts

    def assert_private(self):
        if not self.private:
            self.skipTest('Allgm before 1.1.13 reports the archive path and passes the target as arguments')
        for text in self.collected():
            for value in (SENTINEL, str(self.storage), self.source, str(self.identity)):
                self.assertNotIn(value, text)

    def test_backup_success_failure_verbose_and_check_paths(self):
        first = self.control('openwrt-backup', '--limit', 'openwrt_router')
        self.assertEqual(first.returncode, 2, first.stdout + first.stderr)
        self.assertEqual(len(self.bundles('ap-ok')), 1)
        self.assertEqual(self.bundles('ap-down'), [])
        verbose = self.control('openwrt-backup', '--limit', 'openwrt_router', '-vvvv')
        self.assertEqual(verbose.returncode, 2)
        self.assertIn('EXEC', verbose.stdout)
        self.assertEqual(len(self.bundles('ap-ok')), 2)
        check = self.control('openwrt-backup', '--limit', 'openwrt_router', '--check')
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
        preview = self.control('openwrt-backup', '--limit', 'ap-ok', '--retention-preview', '-vvvv')
        self.assertEqual(preview.returncode, 0, preview.stdout + preview.stderr)
        (self.work / 'fail-mount').touch()
        failed = self.control('openwrt-backup', '--limit', 'ap-ok', '-vvvv')
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn('Verify the exact writable backup mount', failed.stdout + failed.stderr)
        self.assertEqual(len(self.bundles('ap-ok')), 2)
        database = self.database.read_bytes().decode('utf-8', 'replace')
        self.assertIn('ap-down', database)
        self.assert_private()

    def test_ssh_configuration_mismatch_reports_neutral_reason(self):
        self.env['FAKE_SSH_CONFIG'] = 'port 2222\nidentityfile /different\nidentitiesonly yes'
        result = self.control('openwrt-backup', '--limit', 'ap-ok', '-vvvv')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Read the OpenWrt archive and package list', result.stdout + result.stderr)
        self.assertEqual(self.bundles('ap-ok'), [])
        self.assert_private()


if __name__ == '__main__':
    unittest.main()
