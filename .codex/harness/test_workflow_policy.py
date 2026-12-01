#!/usr/bin/env python3
"""Behavioral regressions for skill routing and verification policy."""

from pathlib import Path
import json
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / '.codex' / 'harness'))
sys.path.insert(0, str(ROOT / '.codex' / 'hooks'))

from pr_evidence import requirements_for_changed_files
from skill_routing import route_names
from verification_policy import SURFACES, ALL_CHECKS, kit_profile


class ChangeClassificationTests(unittest.TestCase):
    def classify(self, *paths, stdin=''):
        result = subprocess.run(
            [sys.executable, str(ROOT / '.codex/harness/verification_policy.py'),
             '--github-output', *paths], input=stdin, capture_output=True, text=True,
        )
        self.assertEqual(0, result.returncode, result.stderr)
        flags = dict(line.split('=', 1) for line in result.stdout.splitlines())
        self.assertEqual({name.replace('-', '_') + '_changed' for name in SURFACES} | {'infra_changed'}, set(flags))
        self.assertTrue(set(flags.values()) <= {'true', 'false'})
        return {name.removesuffix('_changed').replace('_', '-') for name, value in flags.items() if value == 'true'}

    def test_services_and_shared_dependencies_select_their_consumers(self):
        cases = {
            'apps/property-data/core/example.java': {'backend'},
            'apps/source-data/example.java': {'source-data'},
            'apps/web/src/example.tsx': {'frontend'},
            'apps/admin/service/example.java': {'admin-service'},
            'apps/admin/web/src/example.tsx': {'admin-web'},
            'apps/user/service/example.java': {'user-service', 'chat-bff'},
            'apps/ai/ai_service/example.py': {'ai'},
            'apps/chat-bff/example.java': {'chat-bff'},
            'apps/ml/example.py': {'ml'},
            'libs/rtms-ingest-core/example.java': {'backend', 'source-data'},
            'libs/security-jwt-core/example.java': {'backend', 'admin-service', 'user-service', 'chat-bff'},
            'libs/user-auth-contract/example.java': {'user-service', 'chat-bff'},
            'tools/eslint/example.mjs': {'frontend', 'admin-web'},
            'infra/nginx/property-public.conf': {'backend', 'infra'},
            'infra/docker-compose.local.yml': {'backend', 'source-data', 'user-service', 'chat-bff', 'ai', 'ml', 'infra'},
            'build.gradle': {'backend'},
        }
        for path, expected in cases.items():
            with self.subTest(path=path):
                self.assertEqual(expected, self.classify(path))

    def test_contract_docs_select_consumers_but_general_docs_do_not(self):
        cases = {
            'docs/API_CONTRACT.md': {'backend', 'frontend'},
            'docs/DATA_STORAGE.md': {'backend', 'source-data'},
            'docs/USER_SERVICE_PLAN.md': {'user-service', 'chat-bff'},
            'docs/CHATBOT_API_CONTRACT.md': {'ai', 'chat-bff'},
            'docs/AI_SERVICE_PLAN.md': {'ai', 'chat-bff'},
            'docs/CHATBOT_CAPABILITY_REGISTRY.md': {'ai'},
            'docs/CHATBOT_DATA_SOURCES.md': {'ai'},
            'docs/adr/0001-evidence-grounded-chatbot-and-browser-memory.md': {'ai', 'chat-bff'},
            'docs/INFRA_AND_ENV.md': {'backend', 'source-data', 'user-service', 'chat-bff', 'ai', 'infra'},
            'docs/README.md': set(),
            'apps/web-other/example.tsx': set(),
        }
        for path, expected in cases.items():
            with self.subTest(path=path):
                self.assertEqual(expected, self.classify(path))

    def test_shared_ci_policy_and_manual_dispatch_select_all_gates(self):
        for path in ('.dockerignore', '.github/workflows/ci.yml',
                     '.codex/harness/verification_policy.py', '--manual'):
            with self.subTest(path=path):
                self.assertEqual(set(SURFACES) | {'infra'}, self.classify(path))

    def test_stdin_empty_input_duplicates_and_path_arguments(self):
        self.assertEqual(set(), self.classify())
        self.assertEqual({'frontend', 'backend'}, self.classify(
            stdin='apps/web/src/한글 공간.tsx\n\napps/property-data/example.java\napps/web/src/한글 공간.tsx\n'))
        self.assertEqual({'frontend'}, self.classify('apps/web/src/space name.tsx', stdin='apps/ai/example.py\n'))


class WorkflowPolicyTests(unittest.TestCase):
    def commands(self, path):
        return requirements_for_changed_files([path]).commands

    def test_web_changes_require_lint_test_and_build(self):
        commands = self.commands('apps/web/src/features/map/example.tsx')
        for script in ('lint', 'test', 'build'):
            self.assertIn(f'cd apps/web && npm run {script}', commands)

    def test_each_service_has_its_own_gate(self):
        cases = {
            'apps/user/service/app/src/main/java/Example.java': 'cd apps/user/service && ./gradlew userServiceQualityCheck',
            'apps/admin/service/app/src/main/java/Example.java': 'cd apps/admin/service && ./gradlew adminServiceQualityCheck',
            'apps/source-data/src/main/java/Example.java': 'cd apps/source-data && ./gradlew sourceDataQualityCheck',
            'apps/ai/app/example.py': 'cd apps/ai && uv run pytest',
            'apps/chat-bff/src/main/java/Example.java': 'cd apps/chat-bff && ./gradlew chatBffQualityCheck',
            'apps/admin/web/src/example.tsx': 'cd apps/admin/web && npm run lint',
        }
        for path, command in cases.items():
            with self.subTest(path=path):
                self.assertIn(command, self.commands(path))

    def test_shared_security_library_checks_consumers(self):
        commands = self.commands('libs/security-jwt-core/src/main/java/Example.java')
        for service, gate in [('property-data', 'backendQualityCheck'), ('admin/service', 'adminServiceQualityCheck'), ('user/service', 'userServiceQualityCheck'), ('chat-bff', 'chatBffQualityCheck')]:
            self.assertIn(f'cd apps/{service} && ./gradlew {gate}', commands)

    def test_terraform_change_requires_terraform_checks(self):
        commands = self.commands('infra/terraform/budget-production/main.tf')
        self.assertIn('terraform fmt -check -recursive infra/terraform', commands)
        self.assertIn('terraform -chdir=infra/terraform/budget-production validate', commands)

    def test_skill_changes_check_routing_and_policy(self):
        commands = self.commands('.agents/skills/frontend-web/SKILL.md')
        self.assertIn('python3 .codex/harness/skill_routing.py --self-test', commands)
        self.assertIn('python3 .codex/harness/test_workflow_policy.py', commands)

    def test_ci_policy_edits_require_workflow_checks_without_app_builds(self):
        for path in ('.github/workflows/ci.yml', '.codex/harness/verification_policy.py'):
            with self.subTest(path=path):
                commands = self.commands(path)
                self.assertIn('python3 .codex/harness/test_workflow_policy.py ChangeClassificationTests', commands)
                self.assertIn('bash .github/scripts/test-action-pinning.sh', commands)
                self.assertIn('bash .github/scripts/test-verify-release-eligibility.sh', commands)
                self.assertFalse(any(command.startswith('cd apps/') for command in commands), commands)
                self.assertNotIn('bash infra/nginx/test-property-public.sh', commands)

    def test_ci_policy_edit_keeps_checks_for_app_files_in_the_same_diff(self):
        commands = requirements_for_changed_files([
            '.github/workflows/ci.yml', 'apps/web/src/example.tsx',
            'apps/property-data/core/example.java',
        ]).commands
        self.assertIn('cd apps/property-data && ./gradlew backendQualityCheck', commands)
        for name in ('lint', 'test', 'build'):
            self.assertIn(f'cd apps/web && npm run {name}', commands)

    def test_target_paths_do_not_invent_behavior_changes_or_slice_dependencies(self):
        for mode in ('plan', 'execute', 'gate'):
            for target in ('planning-only', 'backend', 'frontend', 'both', 'infra'):
                with self.subTest(mode=mode, target=target):
                    skills = route_names(mode, target)
                    self.assertNotIn('$tdd', skills)
                    self.assertNotIn('$vertical-slice-implementation', skills)

    def test_other_public_services_get_contract_checkpoint(self):
        for service in ('user-service', 'admin-service', 'ai', 'chat-bff'):
            with self.subTest(service=service):
                self.assertIn('$api-contract', route_names('gate', service))

    def test_design_is_not_added_to_automatic_flows(self):
        for mode in ('plan', 'execute', 'gate', 'recover'):
            self.assertNotIn('$home-search-design', route_names(mode, 'both'))

    def test_registry_uses_existing_scripts_tasks_and_documents(self):
        for surface in SURFACES.values():
            for doc in surface.docs:
                self.assertTrue((ROOT / doc).is_file(), doc)
            for check in surface.checks:
                cwd = ROOT / check.cwd
                self.assertTrue(cwd.is_dir(), check.cwd)
                if check.argv[:2] == ('npm', 'run'):
                    scripts = json.loads((cwd / 'package.json').read_text())['scripts']
                    self.assertIn(check.argv[2], scripts)
                elif check.argv[0] == './gradlew':
                    self.assertTrue((cwd / 'gradlew').is_file())
                    declarations = '\n'.join(path.read_text() for path in cwd.glob('*.gradle*') if path.is_file())
                    self.assertIn(check.argv[1], declarations)
        for check in ALL_CHECKS:
            if check.argv[0] == 'bash':
                self.assertTrue((ROOT / check.argv[1]).is_file())


    def test_export_has_no_machine_path_and_preserves_web_lint(self):
        profile = kit_profile()
        self.assertNotIn('/Users/', json.dumps(profile))
        web = [row for row in profile['checks'] if row['id'].startswith('frontend-')]
        self.assertEqual([['npm', 'run', name] for name in ('lint', 'test', 'build')], [row['argv'] for row in web])

    def test_harness_can_execute_every_registry_check_without_shell_eval(self):
        from home_flow import KNOWN_VERIFICATION_COMMANDS
        for check in ALL_CHECKS:
            for target in ('backend', 'frontend'):
                self.assertEqual((check.cwd, list(check.argv)), KNOWN_VERIFICATION_COMMANDS[target][check.command])


if __name__ == '__main__':
    unittest.main(verbosity=2)
