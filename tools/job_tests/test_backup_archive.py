"""Exercise archive, publication, retention and restore with synthetic files only."""

from contextlib import redirect_stdout
from datetime import UTC, datetime, timedelta, timezone
import fcntl
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

import yaml

ROOT = Path(__file__).resolve().parents[2]
BACKUP = ROOT / 'playbooks/backup'
SSS_OUTPUT = '/root/rescue/SSS/ausgaben'
RUN_ID = '0123456789abcdef' * 2
# Built at runtime so this file itself never looks like a share.
SHARE = '|'.join(['SSS1', RUN_ID, 'master', '2', '3', '1-' + 'ab' * 16, 'cd' * 8])
POLICY = {'days': 14, 'weeks': 0, 'months': 0}


def commands(node):
    """Yield every command task, including those in blocks and plays."""
    if isinstance(node, list):
        for item in node:
            yield from commands(item)
    elif isinstance(node, dict):
        if 'ansible.builtin.command' in node:
            yield node['ansible.builtin.command']
        for key in ('tasks', 'pre_tasks', 'block', 'always', 'rescue'):
            yield from commands(node.get(key))


def script(name):
    (command,) = commands(yaml.safe_load((BACKUP / name).read_text()))
    return command['stdin']


def tar(path, members):
    with tarfile.open(path, 'w:gz') as archive:
        for name, content in members.items():
            member = tarfile.TarInfo(name)
            if content is None:
                member.type = tarfile.DIRTYPE
                archive.addfile(member)
            else:
                member.size = len(content)
                archive.addfile(member, io.BytesIO(content))


class Fixture(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.source = self.root / 'source'
        self.source.mkdir()
        self.stage = self.root / 'stage'
        self.stage.mkdir()
        self.archive = self.stage / 'backup.tar.gz'
        self.storage = self.root / 'storage'
        self.storage.mkdir()
        (self.storage / '.mount_ok').touch()
        self.locks = self.root / 'tmp'
        self.locks.mkdir()
        self.protected = self.source / 'rescue/SSS/ausgaben'

    def collect(self, *sources, kind='scripts'):
        code = script('tasks/linux.yml')
        self.assertEqual(code.count(SSS_OUTPUT), 1)
        # Redirect the fixed production path into the fixture.
        code = code.replace(SSS_OUTPUT, str(self.protected))
        return subprocess.run(
            [sys.executable, '-', str(self.archive), kind, json.dumps([str(s) for s in sources])],
            input=code,
            capture_output=True,
            text=True,
        )

    def members(self):
        with tarfile.open(self.archive) as archive:
            return {'/' + name for name in archive.getnames()}

    def publish(self, kind='scripts', policy=None):
        config = {
            'root': str(self.storage),
            'host': 'fixture',
            'kind': kind,
            'stage': str(self.stage),
            'retention': policy or POLICY,
        }
        return subprocess.run(
            [sys.executable, '-', json.dumps(config)],
            input=script('tasks/commit.yml'),
            env=dict(os.environ, TMPDIR=str(self.locks), ANSIBLE_BACKUP_RECEIPT=''),
            capture_output=True,
            text=True,
        )

    @property
    def target(self):
        return self.storage / 'Confbackups/autobackup/fixture/scripts'

    def old(self, age, host='fixture', content=b'old'):
        """Publish a synthetic record in the past."""
        created = datetime.now(UTC) - age
        identifier = created.strftime('controller-auto-%Y%m%dT%H%M%SZ-') + os.urandom(6).hex()
        folder = self.target / identifier
        folder.mkdir(parents=True)
        tar(folder / 'backup.tar.gz', {'old': content})
        record = {
            'owner': 'controller-autobackup-v1',
            'host': host,
            'kind': 'scripts',
            'id': identifier,
            'created_at': created.isoformat(),
            'files': {'backup.tar.gz': hashlib.sha256((folder / 'backup.tar.gz').read_bytes()).hexdigest()},
        }
        (folder / 'manifest.json').write_text(json.dumps(record))
        return folder


class Collection(Fixture):
    def test_paths_are_literal(self):
        names = ['$HOME', '${USER}', '~', '*', 'two  spaces ', "quote'\"", 'ümlaut', '-dash']
        for name in names:
            (self.source / name).mkdir()
            (self.source / name / 'file').write_text(name)
        result = self.collect(*(self.source / name for name in names))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertLessEqual({str(self.source / name / 'file') for name in names}, self.members())

    def test_no_backup_command_expands_variables(self):
        found = 0
        for path in [*BACKUP.glob('*.y*ml'), *BACKUP.glob('tasks/*.yml')]:
            for command in commands(yaml.safe_load(path.read_text())):
                found += 1
                self.assertIs(command.get('expand_argument_vars'), False, path)
        self.assertEqual(found, 4)

    def test_invalid_sources_are_rejected(self):
        for source in ('/', '//', '/.', 'relative', f'{self.source}/../source', str(self.source / 'missing')):
            with self.subTest(source=source):
                self.assertNotEqual(self.collect(source).returncode, 0)

    def test_sources_without_payload_are_rejected(self):
        (self.source / 'empty').mkdir()
        (self.source / 'empty/zero').touch()
        (self.source / 'real').write_text('data')
        (self.source / 'link').symlink_to('real')
        for name in ('empty', 'link'):
            with self.subTest(name=name):
                result = self.collect(self.source / name)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('Keine Nutzdaten', result.stderr)


class SecretExclusion(Fixture):
    def secret_set(self, folder, marker='manifest.json'):
        folder.mkdir(parents=True)
        (folder / marker).write_text(json.dumps({'satz_id': RUN_ID, 'people': []}))
        (folder / 'person.txt').write_text('letter')

    def assert_kept_only(self, *expected):
        result = self.collect(self.source)
        self.assertEqual(result.returncode, 0, result.stderr)
        with tarfile.open(self.archive) as archive:
            files = {'/' + m.name for m in archive if not m.isdir()} - {'/CONTROLLER-BACKUP.json'}
            metadata = json.load(archive.extractfile('CONTROLLER-BACKUP.json'))
        self.assertEqual(files, {str(self.source / name) for name in expected})
        self.assertTrue(metadata['excluded_sss_secrets'])
        self.assertEqual(json.loads(result.stdout)['excluded_sss_secrets'], len(metadata['excluded_sss_secrets']))
        return metadata

    def test_output_folder_is_excluded_but_recovery_tools_remain(self):
        self.protected.mkdir(parents=True)
        (self.protected / 'anything').write_text('no marker')
        (self.protected.parent / 'offline').mkdir()
        (self.protected.parent / 'offline/recover.py').write_text('tool')
        metadata = self.assert_kept_only('rescue/SSS/offline/recover.py')
        self.assertEqual(metadata['excluded_sss_secrets'], [str(self.protected).lstrip('/')])
        self.assertNotIn(str(self.protected), self.members())

    def test_moved_sets_are_excluded(self):
        (self.source / 'keep').write_text('keep')
        self.secret_set(self.source / 'copy' / RUN_ID)
        self.secret_set(self.source / 'incomplete', 'UNVOLLSTAENDIG')
        self.assert_kept_only('keep')

    def test_loose_letters_and_hardlinks_are_excluded(self):
        (self.source / 'keep').write_text('keep')
        for share in (SHARE, SHARE.replace('SSS1', 'SSS2')):
            (self.source / share[:4]).write_text(f'<pre>{share}</pre>')
        os.link(self.source / 'SSS1', self.source / 'other-name.bak')
        self.assert_kept_only('keep')

    def test_wrapped_and_utf16_shares_are_excluded(self):
        (self.source / 'keep').write_text('keep')
        (self.source / 'keep-utf16').write_text('Use SSS1 or SSS2 shares.', encoding='utf-16')
        for index, separator in enumerate(('\n', '\r\n  ', '\t', ' ')):
            wrapped = separator.join(SHARE[i : i + 2] for i in range(0, len(SHARE), 2))
            for encoding in ('utf-8', 'utf-16', 'utf-16-le', 'utf-16-be'):
                (self.source / f'share-{index}-{encoding}').write_bytes(wrapped.encode(encoding))
        self.assert_kept_only('keep', 'keep-utf16')

    def test_output_folder_behind_symlinked_parent_is_excluded(self):
        (self.source / 'keep').write_text('keep')
        (self.source / 'data/SSS/ausgaben').mkdir(parents=True)
        (self.source / 'data/SSS/ausgaben/file').write_text('secret')
        (self.source / 'rescue').symlink_to('data')
        self.assert_kept_only('keep', 'rescue')

    def test_ordinary_manifest_is_kept(self):
        (self.source / 'app').mkdir()
        (self.source / 'app/manifest.json').write_text('{"name": "app"}')
        (self.source / 'app/notes').write_text('Use SSS1 or SSS2 shares.')
        self.assertEqual(self.collect(self.source).returncode, 0)
        self.assertLessEqual({str(self.source / 'app/manifest.json'), str(self.source / 'app/notes')}, self.members())

    def test_protected_sources_are_rejected(self):
        self.secret_set(self.protected / RUN_ID)
        self.secret_set(self.source / 'copy')
        alias = self.root / 'alias'
        alias.symlink_to(self.protected)
        for source in (
            self.protected,
            self.protected / RUN_ID,
            alias / RUN_ID,
            self.source / 'copy',
            self.source / 'copy/person.txt',
        ):
            with self.subTest(source=source):
                result = self.collect(source)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('SSS', result.stderr)


class Publication(Fixture):
    def test_invalid_archives_leave_storage_and_old_backups_alone(self):
        old = self.old(timedelta(days=400))
        cases = {
            'metadata only': {'CONTROLLER-BACKUP.json': b'{}'},
            'directories and empty files': {'etc': None, 'etc/empty': b''},
            'secret output': {'etc/file': b'x', 'root/rescue/SSS/ausgaben/set/a.txt': b'x'},
            'dotted secret output': {'etc/file': b'x', './root/rescue/SSS/ausgaben/a.txt': b'x'},
            'traversal': {'../file': b'x'},
        }
        for name, members in cases.items():
            with self.subTest(name):
                tar(self.archive, members)
                self.assertNotEqual(self.publish().returncode, 0)
                self.assertEqual(list(self.target.iterdir()), [old])

    def test_missing_mount_prevents_publication(self):
        tar(self.archive, {'file': b'x'})
        (self.storage / '.mount_ok').unlink()
        self.assertNotEqual(self.publish().returncode, 0)
        self.assertFalse((self.storage / 'Confbackups').exists())

    def test_retention_removes_only_expired_own_archives(self):
        recent = self.old(timedelta(days=2))
        expired = self.old(timedelta(days=40))
        foreign = self.old(timedelta(days=40), host='other')
        tampered = self.old(timedelta(days=41))
        tar(tampered / 'backup.tar.gz', {'old': b'changed'})
        broken = self.old(timedelta(days=43))
        (broken / 'backup.tar.gz').write_bytes(b'no archive')
        extra = self.old(timedelta(days=42))
        (extra / 'note').touch()
        tar(self.archive, {'file': b'x'})
        result = self.publish()
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report['removed'], [expired.name])
        self.assertEqual(set(report['protected']), {foreign.name, tampered.name, broken.name, extra.name})
        self.assertEqual(set(self.target.iterdir()), {Path(report['backup']), recent, foreign, tampered, broken, extra})

    def test_retention_keeps_newest_of_each_month(self):
        now = datetime.now(UTC)
        previous = now.replace(day=1) - timedelta(days=1)
        newest = self.old(now - previous)
        older = self.old(now - previous + timedelta(days=3))
        ancient = self.old(timedelta(days=800))
        tar(self.archive, {'file': b'x'})
        result = self.publish(policy={'days': 1, 'weeks': 0, 'months': 12})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(set(json.loads(result.stdout)['removed']), {older.name, ancient.name})
        self.assertTrue(newest.is_dir())

    def test_empty_old_archive_does_not_displace_a_usable_one(self):
        # Both fall into the same month; the newer one holds no data.
        month = datetime.now(UTC).replace(day=1) - timedelta(days=40)
        usable = self.old(datetime.now(UTC) - month.replace(day=10))
        empty = self.old(datetime.now(UTC) - month.replace(day=12), content=b'')
        tar(self.archive, {'file': b'x'})
        result = self.publish(policy={'days': 1, 'weeks': 0, 'months': 12})
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual((report['removed'], list(report['protected'])), ([], [empty.name]))
        self.assertTrue(usable.is_dir())

    def test_changed_archive_does_not_displace_an_intact_one(self):
        # Both fall into the same month; the newer one is readable but no longer matches its checksum.
        month = datetime.now(UTC).replace(day=1) - timedelta(days=40)
        intact = self.old(datetime.now(UTC) - month.replace(day=10))
        changed = self.old(datetime.now(UTC) - month.replace(day=12))
        tar(changed / 'backup.tar.gz', {'old': b'changed'})
        tar(self.archive, {'file': b'x'})
        result = self.publish(policy={'days': 1, 'weeks': 0, 'months': 12})
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual((report['removed'], list(report['protected'])), ([], [changed.name]))
        self.assertTrue(intact.is_dir())

    def test_invalid_manifests_are_left_alone(self):
        folders = []
        for invalid in ([], {'files': ['backup.tar.gz']}, {'files': {'backup.tar.gz': None}}, {'created_at': 'x'}):
            folder = self.old(timedelta(days=40 + len(folders)))
            manifest = folder / 'manifest.json'
            record = {**json.loads(manifest.read_text()), **invalid} if invalid else invalid
            manifest.write_text(json.dumps(record))
            folders.append(folder)
        tar(self.archive, {'file': b'x'})
        result = self.publish()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['removed'], [])
        self.assertTrue(all((folder / 'backup.tar.gz').is_file() for folder in folders))

    def test_unconfirmed_new_archive_stops_retention(self):
        expired = self.old(timedelta(days=40))
        tar(self.archive, {'file': b'x'})
        code = script('tasks/commit.yml')
        call = 'publish_attempts = publish(root, partial, final)'
        self.assertEqual(code.count(call), 1)
        # Simulate storage that damages the archive right after publication.
        code = code.replace(call, call + "; (final / 'backup.tar.gz').write_bytes(b'damaged')")
        with patch(f'{__name__}.script', return_value=code):
            result = self.publish()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('keine Retention', result.stderr)
        self.assertTrue((expired / 'backup.tar.gz').is_file())


class Retention(Fixture):
    """Run the embedded script in-process with a fixed clock and injected storage faults."""

    NOW = datetime(2026, 12, 16, 12, 0, tzinfo=UTC)  # Wednesday
    POLICY = {'days': 7, 'weeks': 3, 'months': 3}

    def setUp(self):
        super().setUp()
        self.code = {'__name__': 'commit'}
        exec(compile(script('tasks/commit.yml'), 'commit.yml', 'exec'), self.code)
        environment = patch.dict(os.environ, {'ANSIBLE_BACKUP_RECEIPT': str(self.root / 'receipt')})
        environment.start()
        self.addCleanup(environment.stop)
        temporary = patch.object(tempfile, 'gettempdir', return_value=str(self.locks))
        temporary.start()
        self.addCleanup(temporary.stop)
        tar(self.archive, {'file': b'new'})

    def destination(self, kind='scripts'):
        if kind == 'openwrt':
            return self.storage / 'Confbackups/openwrt/autobackup/fixture'
        return self.storage / 'Confbackups/autobackup/fixture' / kind

    def generation(self, created, kind='scripts', stamp=None, **changes):
        identifier = (
            f'controller-auto-{stamp or created.astimezone(UTC).strftime("%Y%m%dT%H%M%SZ")}-{os.urandom(6).hex()}'
        )
        folder = self.destination(kind) / identifier
        folder.mkdir(parents=True)
        tar(folder / 'backup.tar.gz', {'old': b'old'})
        if kind == 'openwrt':
            (folder / 'packages.txt').write_text('base-files')
        record = {
            'owner': 'controller-autobackup-v1',
            'host': 'fixture',
            'kind': kind,
            'id': identifier,
            'created_at': created.isoformat(),
            'files': {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in folder.iterdir()},
            **changes,
        }
        (folder / 'manifest.json').write_text(json.dumps(record))
        return folder

    def run_script(self, kind='scripts', **config):
        output = io.StringIO()
        error = None
        config = {
            'root': str(self.storage),
            'host': 'fixture',
            'kind': kind,
            'stage': str(self.stage),
            'retention': self.POLICY,
            **config,
        }
        mask = os.umask(0o077)
        try:
            with redirect_stdout(output):
                self.code['run'](config, self.NOW)
        except (RuntimeError, SystemExit) as failure:
            error = failure
        finally:
            os.umask(mask)
        return (json.loads(output.getvalue()) if output.getvalue() else None), error

    def preview(self, kind='scripts', **config):
        report, error = self.run_script(kind, preview=True, stage='', **config)
        self.assertIsNone(error)
        return report

    def snapshot(self):
        return {
            str(path.relative_to(self.root)): (
                path.lstat().st_mode,
                path.lstat().st_mtime_ns,
                path.read_bytes() if path.is_file() else None,
            )
            for path in self.root.rglob('*')
        }

    def test_preview_is_repeatable_and_read_only_and_run_removes_its_only_candidate(self):
        day = self.generation(self.NOW - timedelta(days=2))
        week = self.generation(datetime(2026, 12, 4, 8, tzinfo=UTC))
        candidate = self.generation(datetime(2026, 12, 3, 8, tzinfo=UTC))
        month = self.generation(datetime(2026, 10, 30, 8, tzinfo=UTC))
        before = self.snapshot()
        first = self.preview()
        self.assertEqual(first, self.preview())
        self.assertEqual(self.snapshot(), before)
        decisions = {name: entry['decision'] for name, entry in first['entries'].items()}
        self.assertEqual(
            decisions,
            {day.name: 'behalten', week.name: 'behalten', candidate.name: 'loeschkandidat', month.name: 'behalten'},
        )
        self.assertIn('Neuester', first['entries'][day.name]['reason'])
        self.assertIn('Wochenstand', first['entries'][week.name]['reason'])
        self.assertIn('Monatsstand', first['entries'][month.name]['reason'])
        checksum = hashlib.sha256((candidate / 'backup.tar.gz').read_bytes()).hexdigest()
        self.assertEqual(first['entries'][candidate.name]['files'], {'backup.tar.gz': checksum})

        report, error = self.run_script()
        self.assertIsNone(error)
        self.assertEqual((report['removed'], report['protected'], report['failed']), ([candidate.name], {}, {}))
        self.assertEqual(set(self.destination().iterdir()), {Path(report['backup']), day, week, month})
        self.assertEqual((self.root / 'receipt').read_text(), 'published\n')

    def test_newest_expired_generation_stays_until_a_new_one_is_published(self):
        older = self.generation(self.NOW - timedelta(days=500))
        newest = self.generation(self.NOW - timedelta(days=400))
        entries = self.preview()['entries']
        self.assertEqual(entries[newest.name]['decision'], 'behalten')
        self.assertEqual(entries[older.name]['decision'], 'loeschkandidat')

    def test_created_at_is_compared_in_utc(self):
        local = timezone(timedelta(hours=2))
        created = datetime(2026, 5, 1, 1, 30, tzinfo=local)
        accepted = self.generation(created)
        self.assertIn('20260430T233000Z', accepted.name)
        rejected = self.generation(created, stamp='20260501T013000Z')
        entries = self.preview()['entries']
        self.assertEqual(entries[accepted.name]['created_at'], '2026-04-30T23:30:00+00:00')
        self.assertEqual(entries[rejected.name]['reason'], 'Zeitstempel passt nicht zum Namen')

    def test_foreign_and_suspicious_entries_stay_untouched(self):
        old = self.NOW - timedelta(days=400)
        protected = {
            'future': self.generation(self.NOW + timedelta(days=1)),
            'wrong date': self.generation(old, stamp='20200101T000000Z'),
            'naive date': self.generation(old, created_at=old.replace(tzinfo=None).isoformat()),
            'owner': self.generation(old, owner='someone'),
            'host': self.generation(old, host='other'),
            'kind': self.generation(old, kind='scripts', id='controller-auto-other'),
            'extra': self.generation(old),
            'linked file': self.generation(old),
            'changed': self.generation(old),
            'no manifest': self.generation(old),
            'legacy': self.destination() / '2025-01-01',
            'partial': self.destination() / '.partial-controller-auto-20250101T000000Z-0123456789ab',
            'linked folder': self.destination() / 'controller-auto-20250101T000000Z-0123456789ab',
            'plain file': self.destination() / 'notes.txt',
        }
        (protected['extra'] / 'note').touch()
        archive = protected['linked file'] / 'backup.tar.gz'
        archive.rename(self.root / 'outside.tar.gz')
        archive.symlink_to(self.root / 'outside.tar.gz')
        tar(protected['changed'] / 'backup.tar.gz', {'old': b'changed'})
        (protected['no manifest'] / 'manifest.json').unlink()
        protected['legacy'].mkdir()
        protected['partial'].mkdir()
        protected['linked folder'].symlink_to(self.source)
        protected['plain file'].touch()
        names = {path.name for path in protected.values()}
        before = self.snapshot()
        entries = self.preview()['entries']
        self.assertEqual({name for name, entry in entries.items() if entry['decision'] == 'geschuetzt'}, names)
        self.assertEqual(self.snapshot(), before)
        report, error = self.run_script()
        self.assertIsNone(error)
        self.assertEqual((report['removed'], set(report['protected'])), ([], names))
        after = self.snapshot()
        for name in (key for key in before if '/fixture/scripts/' in key or key == 'outside.tar.gz'):
            self.assertEqual(after[name], before[name], name)

    def test_openwrt_requires_exactly_both_files(self):
        old = self.NOW - timedelta(days=400)
        complete = self.generation(old, 'openwrt')
        missing = self.generation(old, 'openwrt')
        (missing / 'packages.txt').unlink()
        undeclared = self.generation(old, 'openwrt')
        manifest = json.loads((undeclared / 'manifest.json').read_text())
        del manifest['files']['packages.txt']
        (undeclared / 'manifest.json').write_text(json.dumps(manifest))
        changed = self.generation(old, 'openwrt')
        (changed / 'packages.txt').write_text('changed')
        (self.stage / 'packages.txt').write_text('base-files')
        report, error = self.run_script('openwrt')
        self.assertIsNone(error)
        self.assertEqual(report['removed'], [complete.name])
        self.assertEqual(set(report['protected']), {missing.name, undeclared.name, changed.name})

    def test_preview_requires_mount_marker_and_creates_nothing(self):
        before = self.snapshot()
        self.assertEqual((self.preview()['exists'], self.preview()['entries']), (False, {}))
        self.assertEqual(self.snapshot(), before)
        (self.storage / '.mount_ok').unlink()
        report, error = self.run_script(preview=True)
        self.assertIsNone(report)
        self.assertIn('Mount-Markierung', str(error))

    def test_preview_refuses_a_target_in_use(self):
        self.run_script()
        (lockfile,) = self.locks.rglob('*.lock')
        with lockfile.open() as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            _, error = self.run_script(preview=True)
        self.assertIn('laeuft gerade', str(error))

    def test_disabled_rotation_still_publishes(self):
        expired = self.generation(self.NOW - timedelta(days=400))
        report, error = self.run_script(rotate=False)
        self.assertIsNone(error)
        self.assertEqual((report['rotation'], report['removed']), (False, []))
        self.assertTrue(Path(report['backup']).is_dir())
        self.assertTrue((expired / 'manifest.json').is_file())

    def test_blocked_publication_removes_nothing(self):
        expired = self.generation(self.NOW - timedelta(days=400))
        with (
            patch.object(Path, 'rename', side_effect=PermissionError(13, 'busy')),
            patch.object(self.code['time'], 'sleep'),
        ):
            report, error = self.run_script()
        self.assertIsNone(report)
        self.assertIn('Keine Retention', str(error))
        self.assertTrue((expired / 'backup.tar.gz').is_file())
        self.assertFalse((self.root / 'receipt').exists())

    def after_plan(self, action):
        original = self.code['plan']

        def changed(*args):
            result = original(*args)
            action()
            return result

        self.code['plan'] = changed

    def test_candidate_changed_after_planning_is_protected(self):
        swapped = self.generation(self.NOW - timedelta(days=400))
        expired = self.generation(self.NOW - timedelta(days=401))
        self.after_plan(lambda: tar(swapped / 'backup.tar.gz', {'old': b'swapped'}))
        report, error = self.run_script()
        self.assertIsNone(error)
        self.assertEqual((report['removed'], list(report['protected'])), ([expired.name], [swapped.name]))
        self.assertTrue((swapped / 'backup.tar.gz').is_file())

    def test_file_swapped_after_the_final_check_is_protected(self):
        swapped = self.generation(self.NOW - timedelta(days=400))
        original = self.code['verify']
        calls = []

        def verify(folder, record):
            original(folder, record)
            if folder == swapped:
                calls.append(folder)
                if len(calls) == 2:
                    tar(swapped / 'backup.tar.gz', {'other': b'swapped content'})

        self.code['verify'] = verify
        report, error = self.run_script()
        self.assertIsNone(error)
        self.assertEqual((report['removed'], list(report['protected'])), ([], [swapped.name]))
        self.assertTrue((swapped / 'backup.tar.gz').is_file())

    def test_mount_loss_stops_the_cleanup(self):
        folders = [self.generation(self.NOW - timedelta(days=400 + day)) for day in range(2)]
        self.after_plan((self.storage / '.mount_ok').unlink)
        report, error = self.run_script()
        self.assertIsInstance(error, SystemExit)
        self.assertEqual((report['removed'], len(report['failed'])), ([], 1))
        self.assertTrue(all((folder / 'backup.tar.gz').is_file() for folder in folders))

    def test_partial_deletion_is_reported_and_protected_afterwards(self):
        folders = [self.generation(self.NOW - timedelta(days=400 + day)) for day in range(2)]
        original = Path.unlink

        def unlink(path, *args, **kwargs):
            if path.name == 'manifest.json':
                raise PermissionError(13, 'denied')
            return original(path, *args, **kwargs)

        with patch.object(Path, 'unlink', unlink):
            report, error = self.run_script()
        self.assertIsInstance(error, SystemExit)
        self.assertIn('unvollstaendig', str(error))
        ((name, reason),) = report['failed'].items()
        self.assertIn('Bereits entfernt: backup.tar.gz', reason)
        self.assertTrue(Path(report['backup']).is_dir())
        (other,) = [folder for folder in folders if folder.name != name]
        self.assertTrue((other / 'backup.tar.gz').is_file())
        # The next run keeps the remains and continues with the untouched candidate.
        report, error = self.run_script()
        self.assertIsNone(error)
        self.assertEqual((report['removed'], list(report['protected'])), ([other.name], [name]))
        self.assertTrue((self.destination() / name / 'manifest.json').is_file())


class Restore(Fixture):
    def test_published_archive_restores_content_modes_and_links(self):
        (self.source / 'dir $X').mkdir()
        script_file = self.source / 'dir $X/run.sh'
        script_file.write_bytes(b'#!/bin/sh\n\x00\xff')
        script_file.chmod(0o750)
        (self.source / 'link').symlink_to('dir $X/run.sh')
        os.link(script_file, self.source / 'hard')
        (self.source / 'letter').write_text(SHARE)
        result = self.collect(self.source)
        self.assertEqual(result.returncode, 0, result.stderr)
        result = self.publish()
        self.assertEqual(result.returncode, 0, result.stderr)

        backup = Path(json.loads(result.stdout)['backup'])
        record = json.loads((backup / 'manifest.json').read_text())
        data = (backup / 'backup.tar.gz').read_bytes()
        self.assertEqual(record['files']['backup.tar.gz'], hashlib.sha256(data).hexdigest())
        # Same commands as in descriptions/commands/backup.md.
        restore = self.root / 'restore'
        restore.mkdir(mode=0o700)
        subprocess.run(
            ['tar', '-xpzf', str(backup / 'backup.tar.gz'), '-C', str(restore)], check=True, capture_output=True
        )
        restored = restore / str(self.source).lstrip('/')
        self.assertEqual((restored / 'dir $X/run.sh').read_bytes(), script_file.read_bytes())
        self.assertEqual((restored / 'dir $X/run.sh').stat().st_mode, script_file.stat().st_mode)
        self.assertEqual(os.readlink(restored / 'link'), 'dir $X/run.sh')
        self.assertEqual((restored / 'hard').read_bytes(), script_file.read_bytes())
        self.assertFalse((restored / 'letter').exists())


class OpenWrt(Fixture):
    def fetch(self, members):
        tools = self.root / 'bin'
        tools.mkdir(exist_ok=True)
        tar(self.root / 'router.tar.gz', members)
        # ssh runs the remote command locally; sysupgrade copies the fixture.
        (tools / 'ssh').write_text('#!/bin/sh\nfor last; do :; done\nexec sh -c "$last"\n')
        (tools / 'sysupgrade').write_text('#!/bin/sh\ncp "$FIXTURE" "$2"\n')
        for tool in tools.iterdir():
            tool.chmod(0o700)
        config = dict.fromkeys(('common_args', 'extra_args', 'key'), '')
        config.update(host='router', user='root', port=22, output=str(self.archive))
        return subprocess.run(
            [sys.executable, '-', json.dumps(config)],
            input=script('backup_openwrt.yml'),
            env=dict(
                os.environ,
                PATH=str(tools) + os.pathsep + os.environ['PATH'],
                FIXTURE=str(self.root / 'router.tar.gz'),
            ),
            capture_output=True,
            text=True,
        )

    def test_router_sends_only_archives_with_files(self):
        result = self.fetch({'etc': None})
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Archiv ohne Nutzdaten', result.stderr)
        self.assertEqual(self.archive.read_bytes(), b'')
        result = self.fetch({'etc': None, 'etc/config': b'x'})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.archive.read_bytes(), (self.root / 'router.tar.gz').read_bytes())


@unittest.skipUnless(shutil.which('ansible-playbook'), 'ansible-playbook is not installed')
class ControllerPlaybook(Fixture):
    def setUp(self):
        super().setUp()
        self.project = self.root / 'project  ümlaut'
        shutil.copytree(BACKUP, self.project / 'playbooks/backup', ignore=shutil.ignore_patterns('vars'))
        (self.project / 'config').mkdir()
        (self.project / 'config/example.yml').write_text('synthetic: true\n')
        # The fetch task escalates; run its command as the current user instead of using sudo.
        self.become = self.root / 'become'
        self.become.write_text('#!/bin/sh\nwhile [ "$#" -gt 0 ] && [ "$1" != /bin/sh ]; do shift; done\nexec "$@"\n')
        self.become.chmod(0o700)

    def play(self, playbook='backup_controller_configs.yml', **extra):
        variables = {
            'backup_root': str(self.storage),
            'ansible_become_exe': str(self.become),
            'ansible_python_interpreter': sys.executable,
            'backup_controller_python': sys.executable,
            'backup_remote_python': sys.executable,
            **extra,
        }
        home = self.root / 'home'
        home.mkdir(exist_ok=True)
        return subprocess.run(
            [
                'ansible-playbook',
                '-i',
                'localhost,',
                '-c',
                'local',
                str(self.project / 'playbooks/backup' / playbook),
                '-e',
                json.dumps(variables),
            ],
            cwd=self.root,
            env=dict(
                os.environ,
                HOME=str(home),
                ANSIBLE_HOME=str(home / '.ansible'),
                ANSIBLE_LOCALHOST_WARNING='False',
                TMPDIR=str(self.locks),
                LC_ALL='C.UTF-8' if sys.platform != 'darwin' else 'en_US.UTF-8',
            ),
            capture_output=True,
            text=True,
            timeout=180,
        )

    def published(self):
        return sorted((self.storage / 'Confbackups/autobackup/localhost/scripts').glob('controller-auto-*'))

    def test_default_source_is_published_from_a_literal_path(self):
        result = self.play()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        (backup,) = self.published()
        with tarfile.open(backup / 'backup.tar.gz') as archive:
            names = archive.getnames()
        self.assertIn(str(self.project / 'config/example.yml').lstrip('/'), names)
        self.assertFalse([name for name in names if '..' in Path(name).parts])
        self.assertEqual(list(self.locks.glob('controller-s*')), [])

    def test_preview_playbook_changes_nothing_on_the_storage(self):
        def state():
            return {
                path: (path.lstat().st_mtime_ns, path.read_bytes() if path.is_file() else None)
                for path in [self.storage, *self.storage.rglob('*')]
            }

        result = self.play('preview_retention.yml', backup_preview_kind='scripts')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(set(state()), {self.storage, self.storage / '.mount_ok'})
        self.assertEqual(self.play().returncode, 0)
        (backup,) = self.published()
        before = state()
        result = self.play('preview_retention.yml')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(backup.name, result.stdout)
        self.assertIn('changed=0', result.stdout)
        self.assertEqual(state(), before)

    def test_configured_source_stays_literal_through_ansible(self):
        source = self.root / '$HOME' / '~ data'
        source.mkdir(parents=True)
        (source / 'file').write_text('synthetic')
        result = self.play(controller_backup_paths=[str(source)])
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        (backup,) = self.published()
        with tarfile.open(backup / 'backup.tar.gz') as archive:
            self.assertIn(str(source / 'file').lstrip('/'), archive.getnames())

    def test_empty_source_fails_before_transfer(self):
        empty = self.root / 'empty'
        empty.mkdir()
        result = self.play(controller_backup_paths=[str(empty)])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Keine Nutzdaten', result.stdout)
        self.assertNotIn('Archiv auf den Controller', result.stdout)
        self.assertEqual(self.published(), [])


if __name__ == '__main__':
    unittest.main(verbosity=2)
