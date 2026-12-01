#!/usr/bin/env python3
"""Exercise checked-in agent tooling in relocated clones and linked worktrees."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]


class CloneSetupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cache = ROOT / '.cache'
        cache.mkdir(exist_ok=True)
        cls.temporary = tempfile.TemporaryDirectory(prefix='clone-setup-', dir=cache)
        cls.addClassCleanup(cls.temporary.cleanup)
        cls.base = Path(cls.temporary.name).resolve()
        seed = cls.base / 'seed'
        seed.mkdir()
        for directory in ('.codex', '.agents'):
            shutil.copytree(ROOT / directory, seed / directory,
                            ignore=shutil.ignore_patterns('__pycache__', 'reports'))
        for name in ('AGENTS.md', '.gitignore', 'docs/README.md', 'docs/AGENT_WORKFLOW.md'):
            target = seed / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / name, target)
        cls.env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
        # Independent fixture repository: never stage the user's worktree.
        cls.command(['git', 'init', '-q', str(seed)])
        cls.command(['git', '-C', str(seed), 'add', '.'])
        cls.command(['git', '-C', str(seed), '-c', 'user.name=Fixture',
                     '-c', 'user.email=fixture@example.invalid', '-c', 'commit.gpgsign=false',
                     'commit', '-qm', 'fixture'])
        cls.clone = cls.base / "다른 clone $literal ' 공간"
        cls.command(['git', 'clone', '--quiet', '--local', str(seed), str(cls.clone)])
        cls.linked = cls.base / 'linked 작업 공간'
        cls.command(['git', '-C', str(cls.clone), 'worktree', 'add', '--quiet',
                     '--detach', str(cls.linked)])

    @classmethod
    def command(cls, argv, cwd=None, **kwargs):
        return subprocess.run(argv, cwd=cwd or cls.base, env=cls.env, text=True,
                              capture_output=True, check=True, **kwargs)

    def test_harness_roots_follow_each_checkout(self):
        for checkout in (self.clone, self.linked):
            with self.subTest(checkout=checkout.name):
                script = """
import json, sys
from pathlib import Path
root = Path(sys.argv[1])
sys.path[:0] = [str(root / '.codex/harness'), str(root / '.codex/hooks')]
import home_flow, home_pr, hook_common
print(json.dumps([str(home_flow.DEFAULT_MAIN), str(home_pr.DEFAULT_MAIN),
                  str(hook_common.FALLBACK_REPO_ROOT), str(home_flow.REPORT_ROOT),
                  str(home_flow.DEFAULT_WORKTREE_PARENT)]))
"""
                values = json.loads(self.command([sys.executable, '-c', script, str(checkout)]).stdout)
                self.assertEqual([str(checkout)] * 3, values[:3])
                self.assertEqual(str(checkout / '.codex/harness/reports'), values[3])
                self.assertEqual(str(checkout / '.worktrees'), values[4])

    def test_hook_commands_use_the_clone_from_a_subdirectory(self):
        for checkout in (self.clone, self.linked):
            cwd = checkout / 'apps/web'
            cwd.mkdir(parents=True, exist_ok=True)
            config = json.loads((checkout / '.codex/hooks.json').read_text())
            for event, groups in config['hooks'].items():
                for group in groups:
                    for hook in group['hooks']:
                        with self.subTest(checkout=checkout.name, event=event):
                            name = {'PreToolUse': 'pre_tool_use_policy.py'}[event]
                            path = checkout / '.codex/hooks' / name
                            original = path.read_text()
                            try:
                                path.write_text('import json\nfrom pathlib import Path\n'
                                                'print(json.dumps(str(Path(__file__).resolve())))\n')
                                result = self.command(['/bin/sh', '-c', hook['command']], cwd=cwd, input='{}')
                                self.assertEqual(str(path), json.loads(result.stdout or 'null'))
                            finally:
                                path.write_text(original)

    def test_external_references_stay_read_only_after_relocation(self):
        policy = self.clone / '.codex/hooks/pre_tool_use_policy.py'
        for target in ('/opt/references/home-server/File.java',
                       '/opt/references/home-client/File.ts',
                       '/opt/references/saved-ai-exam/skills/example.md',
                       '/opt/references/home-server'):
            with self.subTest(target=target):
                payload = {'cwd': str(self.clone), 'tool_name': 'apply_patch',
                           'tool_input': f'*** Begin Patch\n*** Update File: {target}\n@@\n-old\n+new\n*** End Patch'}
                result = self.command([sys.executable, str(policy)], input=json.dumps(payload))
                self.assertIn('read-only reference', result.stdout)

    def test_configured_reference_with_a_different_name_is_read_only(self):
        target = self.base / 'renamed reference/File.java'
        payload = {'cwd': str(self.clone), 'tool_name': 'apply_patch',
                   'tool_input': f'*** Begin Patch\n*** Update File: {target}\n@@\n-old\n+new\n*** End Patch'}
        result = subprocess.run([sys.executable, str(self.clone / '.codex/hooks/pre_tool_use_policy.py')],
                                env=dict(self.env, HOME_SEARCH_SOURCE_BACKEND=str(target.parent)),
                                cwd=self.clone, input=json.dumps(payload), text=True,
                                capture_output=True, check=True)
        self.assertIn('read-only reference', result.stdout)

    def test_doctor_runs_from_both_checkouts_without_cli_or_credentials(self):
        for checkout in (self.clone, self.linked):
            with self.subTest(checkout=checkout.name):
                before = self.command(['git', 'status', '--porcelain'], cwd=checkout).stdout
                result = self.command([sys.executable, str(checkout / '.codex/harness/home'),
                                       'doctor', '--json'], cwd=checkout / '.codex')
                report = json.loads(result.stdout)
                self.assertEqual('Pass', report['status'])
                self.assertEqual(str(checkout), report['root'])
                self.assertTrue(report['manual_checks'])
                self.assertEqual(before, self.command(['git', 'status', '--porcelain'], cwd=checkout).stdout)

    def test_doctor_reports_a_missing_harness_dependency_without_a_traceback(self):
        path = self.clone / '.codex/harness/verification_policy.py'
        original = path.read_bytes()
        try:
            path.unlink()
            result = subprocess.run([sys.executable, str(self.clone / '.codex/harness/home'),
                                     'doctor', '--json'], cwd=self.clone, env=self.env,
                                    text=True, capture_output=True)
            self.assertEqual(1, result.returncode)
            self.assertEqual('Fail', json.loads(result.stdout)['status'])
            self.assertIn('verification_policy.py', result.stdout)
            self.assertNotIn('Traceback', result.stderr)
        finally:
            path.write_bytes(original)

    def test_doctor_cli_mode_fails_if_cli_is_missing(self):
        script = """
import sys, json
from unittest.mock import patch
sys.path.insert(0, sys.argv[1])
import home_doctor
real_which = home_doctor.shutil.which
with patch.object(home_doctor.shutil, 'which', side_effect=lambda name: None if name == 'codex' else real_which(name)):
    print(json.dumps(home_doctor.inspect_checkout(cli=True)))
"""
        report = json.loads(self.command([sys.executable, '-c', script,
                                         str(self.clone / '.codex/harness')]).stdout)
        self.assertEqual('Fail', report['status'])
        self.assertEqual(['Codex CLI'], [row['name'] for row in report['checks'] if row['status'] == 'fail'])

    def test_real_hook_blocks_dangerous_commands_and_allows_reads(self):
        config = json.loads((self.clone / '.codex/hooks.json').read_text())
        cases = (
            ('PreToolUse', {'tool_name': 'Bash', 'tool_input': {'command': 'git reset --hard'}}, 'deny'),
            ('PreToolUse', {'tool_name': 'Bash', 'tool_input': {'command': 'git status --short'}}, None),
        )
        for event, payload, expected in cases:
            with self.subTest(event=event):
                command = config['hooks'][event][0]['hooks'][0]['command']
                result = self.command(['/bin/sh', '-c', command], cwd=self.clone,
                                      input=json.dumps(dict(payload, cwd=str(self.clone))))
                if expected:
                    self.assertIn(expected, result.stdout)
                else:
                    self.assertEqual('', result.stdout)

    def test_dry_run_works_without_creating_worktrees_or_reports(self):
        for checkout in (self.clone, self.linked):
            with self.subTest(checkout=checkout.name):
                before = self.command(['git', 'status', '--porcelain'], cwd=checkout).stdout
                result = self.command([sys.executable, str(checkout / '.codex/harness/home'), 'dry',
                                       'clone-portability', '--preset', 'harness-policy', '--targets',
                                       'backend', '--no-codex', '--skip-preflight'], cwd=checkout)
                self.assertIn('.worktrees/home-search-api-clone-portability-work', result.stdout)
                self.assertFalse((checkout / '.worktrees').exists())
                self.assertFalse((checkout / '.codex/harness/reports').exists())
                self.assertEqual(before, self.command(['git', 'status', '--porcelain'], cwd=checkout).stdout)


if __name__ == '__main__':
    unittest.main(verbosity=2)
