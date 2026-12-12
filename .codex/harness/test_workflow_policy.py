#!/usr/bin/env python3
"""Behavioral regressions for CI change classification."""

from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / '.codex' / 'harness'))

from verification_policy import SURFACES


class ChangeClassificationTests(unittest.TestCase):
    def classify(self, *paths, stdin=''):
        result = subprocess.run(
            [sys.executable, str(ROOT / '.codex/harness/verification_policy.py'),
             *paths], input=stdin, capture_output=True, text=True,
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
            '.nvmrc': {'frontend', 'admin-web'},
            'apps/user/service/example.java': {'user-service', 'chat-bff'},
            'apps/ai/ai_service/example.py': {'ai'},
            'apps/chat-bff/example.java': {'chat-bff'},
            'apps/ml/example.py': {'ml'},
            'libs/rtms-ingest-core/example.java': {'backend'},
            'libs/security-jwt-core/example.java': {'backend', 'admin-service', 'user-service', 'chat-bff'},
            'libs/user-auth-contract/example.java': {'user-service', 'chat-bff'},
            'tools/eslint/example.mjs': {'frontend', 'admin-web'},
            'infra/nginx/property-public.conf': {'infra'},
            'infra/chatbot/run-local-chatbot.sh': {'infra'},
            'infra/deploy/verify-terraform-plan.sh': {'infra'},
            'infra/images/test-property-images.sh': {'infra'},
            'infra/postgres/init/10-create-service-databases-and-roles.sh': {'backend', 'infra'},
            'apps/source-data/src/main/resources/db/migration/coordinate-source/V1__init.sql': {'backend', 'source-data'},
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
            'docs/fixtures/chatbot-safe-final-v1.json': {'frontend', 'ai', 'chat-bff'},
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


if __name__ == '__main__':
    unittest.main(verbosity=2)
