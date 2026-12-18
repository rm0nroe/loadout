"""Run the installed checkpoint helper against isolated tickets, files and Git refs."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'skills/productivity/checkpoint/scripts/checkpoint.py'


class Checkpoints(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.cwd = Path(tmp.name).resolve()
        self.root = self.cwd / 'private'
        self.path = self.root / 'team' / 'AC-47.md'
        self.backlog = self.cwd / 'BACKLOG.md'
        self.backlog.write_text('AC-47 open\nAC-48 open\n')
        self.sources = {'backlog': 'BACKLOG.md'}
        self.env = dict(os.environ, LOADOUT_CHECKPOINT_DIR=str(self.root),
                        GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull,
                        GIT_TERMINAL_PROMPT='0')

    def run_cli(self, action, payload=None, key='AC-47', scope='team', error=None):
        p = subprocess.run([sys.executable, '-I', str(SCRIPT), action, scope, key],
                           cwd=self.cwd, env=self.env, text=True, capture_output=True,
                           input=json.dumps(payload))
        if error is not None:
            self.assertNotEqual(p.returncode, 0)
            self.assertIn(error, p.stderr)
            self.assertEqual(p.stdout, '')
        else:
            self.assertEqual(p.returncode, 0, p.stderr)
            return json.loads(p.stdout)

    def save(self, expected=None, notes='first', **kwargs):
        return self.run_cli('save', dict(expected=expected, notes=notes, sources=self.sources), **kwargs)

    def load(self, expected, **kwargs):
        return self.run_cli('load', dict(expected=expected, sources=self.sources), **kwargs)

    def test_replace_links_all_versions_idempotent_and_isolated(self):
        self.assertIsNone(self.run_cli('inspect')['expected'])
        first = self.save()['revision']
        data = self.path.read_bytes()
        self.assertEqual(first, sha256(data).hexdigest())
        self.assertEqual(self.save(first)['revision'], first)
        self.assertFalse((self.path.parent / '.history').exists())
        self.assertEqual(self.run_cli('inspect')['expected'], first)
        self.assertNotIn('notes', self.run_cli('inspect'))
        second = self.save(first, 'second')['revision']
        third = self.save(second, 'third')['revision']
        self.assertEqual(self.load(third)['notes'], 'third')
        self.assertEqual(list(self.path.parent.glob('*.md')), [self.path])
        for rev in first, second:
            copy = self.path.parent / '.history' / 'AC-47' / (rev + '.md')
            self.assertEqual(sha256(copy.read_bytes()).hexdigest(), rev)
            self.assertIn(copy.as_uri(), self.path.read_text().split('## Supersedes')[1])
        for target in ({'key':'AC-48'}, {'scope':'other'}):
            rev = self.save(notes='different', **target)['revision']
            self.assertEqual(self.load(rev, **target)['notes'], 'different')
        self.assertEqual(self.load(third)['notes'], 'third')

    def test_newer_work_wins_and_stale_load_has_no_notes(self):
        first = self.save()['revision']
        second = self.save(first, 'newer')['revision']
        self.save(first, 'stale writer', error='inspect again')
        self.load(first, error='inspect again')
        self.assertEqual(self.load(second)['notes'], 'newer')
        self.backlog.write_text('AC-47 done')
        self.load(second, error='refresh required: backlog')
        self.backlog.unlink()
        self.load(second, error='backlog missing')
        self.assertEqual(self.run_cli('inspect')['expected'], second)

    def test_remote_observations_and_source_loss(self):
        pr = dict(id='forge/team/pr/4', head='1'*40, base='develop', base_head='2'*40,
                  state='open', revision='v1')
        ticket = dict(id='tracker/team/AC-47', state='open', revision='r1')
        self.sources = dict(pr=pr, tracker=ticket)
        rev = self.save()['revision']
        self.assertEqual(self.load(rev)['notes'], 'first')
        for obj, field, value in [(pr,'head','3'*40), (pr,'base','release'), (pr,'base_head','4'*40),
                                  (pr,'state','merged'), (pr,'revision','reviewed'),
                                  (ticket,'state','closed'), (ticket,'revision','r2')]:
            original = obj[field]
            obj[field] = value
            self.load(rev, error='refresh required')
            obj[field] = original
        pr['head'] = 'short'
        self.load(rev, error='full PR head')
        pr['head'] = '1'*40
        ticket['id'] = 'other'
        self.save(rev, error='wrong tracker')
        del self.sources['tracker']
        self.load(rev, error='tracker')
        self.save(rev, error='drop a source')
        self.sources.clear()
        self.load(rev, error='supply fresh sources')

    def test_closed_record_cannot_resume_even_after_resave(self):
        self.sources = {"tracker": dict(id='board/AC-47', state='Done', revision='42')}
        rev = self.save()['revision']
        self.load(rev, error='tracker is done')

    def test_tracker_only_without_git_or_a_provider_cli(self):
        self.env['PATH'] = ''
        record = dict(id='board/team/47', state='Working',
                      revision={'owner': 'dev', 'comments': ['one'], 'labels': ['a', 'b']})
        self.sources = {'tracker': record}
        rev = self.save()['revision']
        self.assertNotIn('comments', self.path.read_text())
        record['revision'] = dict(reversed(list(record['revision'].items())))
        self.assertEqual(self.load(rev)['notes'], 'first')
        self.assertEqual(self.save(rev)['revision'], rev)
        record['revision']['comments'].append('two')
        self.load(rev, error='refresh required: tracker')
        record['revision'] = {}
        self.save(rev, error='revision')

    def test_local_work_file_without_git_or_network(self):
        self.env['PATH'] = ''
        work = self.cwd / 'work queue.txt'
        work.write_text('47 ready')
        self.sources = {'backlog': work.name}
        rev = self.save()['revision']
        self.assertEqual(self.load(rev)['notes'], 'first')
        work.write_text('47 blocked')
        self.load(rev, error='refresh required: backlog')

    def test_provider_only_merge_request(self):
        self.env['PATH'] = ''
        mr = dict(id='forge.example/team/project/merge_requests/4', head='a'*40,
                  base='release/next', base_head='b'*40, state='opened',
                  revision={'checks': ['passed'], 'reviews': ['pending']})
        self.sources = {'pr': mr}
        rev = self.save()['revision']
        self.assertEqual(self.load(rev)['notes'], 'first')
        mr['revision']['reviews'] = ['changes requested']
        self.load(rev, error='refresh required: pr')

    def test_no_path_traversal_symlinks_or_reserved_keys(self):
        for key in ['..', 'a/b', 'a..b', 'launch-run-abc', 'SendIt-123', 'a\\b', '.history']:
            self.save(key=key, error='blocked')
        self.save(scope='../bad', error='blocked')
        self.path.parent.mkdir(parents=True)
        self.path.symlink_to(self.backlog)
        self.save(error='symlink')
        self.run_cli('inspect', error='symlink')
        self.path.unlink()
        rev = self.save()['revision']
        (self.path.parent / '.history').symlink_to(self.cwd, target_is_directory=True)
        self.save(rev, 'second', error='symlink')
        self.assertEqual(self.load(rev)['notes'], 'first')

    def test_old_notes_and_lock(self):
        prior = self.cwd / 'AC-47-v2-2026-10-30.md'
        prior.write_text('old')
        payload = dict(expected=None, sources=self.sources, prior=[str(prior)], notes='current')
        rev = self.run_cli('save', payload)['revision']
        self.assertIn(prior.as_uri(), self.path.read_text())
        self.assertEqual(prior.read_text(), 'old')
        payload['expected'] = rev
        self.assertEqual(self.run_cli('save', payload)['revision'], rev)
        (self.path.parent / '.AC-47.lock').mkdir()
        self.save(rev, 'conflict', error='blocked')
        self.assertEqual(self.load(rev)['notes'], 'current')

    def test_untrusted_or_malformed_file_blocks_save_and_load(self):
        revision = self.save()['revision']
        self.path.write_text(self.path.read_text().replace('first', 'changed'))
        self.load(revision, error='invalid checkpoint')
        self.save(revision, error='invalid checkpoint')
        self.assertTrue(self.path.read_text().endswith('changed'))

    @unittest.skipUnless(sys.platform == 'darwin', 'macOS system symlink')
    def test_system_tmp_alias(self):
        with tempfile.TemporaryDirectory(dir='/tmp') as tmp:
            self.env['LOADOUT_CHECKPOINT_DIR'] = tmp
            rev = self.save()['revision']
            self.assertEqual(self.load(rev)['notes'], 'first')

    def test_git_branch_changes_and_live_target(self):
        def git(*args, content=None):
            return subprocess.check_output(['git', *args], cwd=self.cwd, env=self.env,
                                           input=content, text=True).strip()
        # Isolated refs from existing objects. No commit, network or user configuration.
        git('init', '-q', '-b', 'feature')
        obj = git('hash-object', '-t', 'tree', '-w', '--stdin', content='')
        def commit(label):
            return git('hash-object', '-t', 'commit', '-w', '--stdin',
                       content=f'tree {obj}\nauthor Test <test@example.com> 1 +0000\n'
                               f'committer Test <test@example.com> 1 +0000\n\n{label}\n')
        a, b = commit('one'), commit('two')
        git('update-ref', 'refs/heads/feature', a)
        git('update-ref', 'refs/heads/develop', a)
        git('remote', 'add', 'upstream', str(self.cwd))
        git('config', 'status.showUntrackedFiles', 'all')
        (self.cwd / '.git/info/exclude').write_text('/private/\n')
        self.sources = {'git':True, 'base':dict(remote='upstream', branch='develop')}
        rev = self.save()['revision']
        self.assertEqual(self.load(rev)['notes'], 'first')
        git('update-ref', 'refs/heads/develop', b)
        self.load(rev, error='refresh required: base')
        git('update-ref', 'refs/heads/develop', a)
        git('update-ref', 'refs/heads/feature', b)
        self.load(rev, error='refresh required: git')
        git('update-ref', 'refs/heads/feature', a)
        self.backlog.write_text('AC-47 now blocked')
        self.load(rev, error='refresh required: git')
        self.backlog.write_text('AC-47 open\nAC-48 open\n')
        git('update-ref', 'refs/pull/52/head', a)
        self.sources['pr'] = dict(id='forge/project/pull/52', head=a, base='develop',
                                  base_head=a, state='open', revision='r1',
                                  remote='upstream', ref='refs/pull/52/head')
        rev = self.save(rev)['revision']
        self.assertEqual(self.load(rev)['notes'], 'first')
        git('update-ref', 'refs/pull/52/head', b)
        self.load(rev, error='PR head and live ref disagree')
        self.sources['pr']['head'] = b
        self.load(rev, error='refresh required: pr')
        git('update-ref', '-d', 'refs/heads/develop')
        self.load(rev, error='blocked')


if __name__ == '__main__':
    unittest.main()
