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

    def test_hook_allows_routine_edits_from_a_subdirectory(self):
        cwd = self.clone / 'apps/web'
        cwd.mkdir(parents=True, exist_ok=True)
        for path in ('README.md', 'AGENTS.md', 'infra/nginx/property-public.conf',
                     'apps/property-data/core/src/main/java/Example.java'):
            with self.subTest(path=path):
                payload = {'cwd': str(cwd), 'tool_name': 'apply_patch',
                           'tool_input': f'*** Begin Patch\n*** Update File: {self.clone / path}\n@@\n-old\n+new\n*** End Patch'}
                result = self.command([sys.executable, str(self.clone / '.codex/hooks/pre_tool_use_policy.py')],
                                      cwd=cwd, input=json.dumps(payload))
                self.assertEqual('', result.stdout)


if __name__ == '__main__':
    unittest.main(verbosity=2)
