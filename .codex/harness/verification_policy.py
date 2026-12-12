#!/usr/bin/env python3
"""Select CI service jobs from changed repository paths without executing checks."""

from __future__ import annotations

import argparse
import sys


SURFACES = {
    'backend': 'apps/property-data/',
    'frontend': 'apps/web/',
    'user-service': 'apps/user/service/',
    'admin-service': 'apps/admin/service/',
    'admin-web': 'apps/admin/web/',
    'source-data': 'apps/source-data/',
    'ai': 'apps/ai/',
    'chat-bff': 'apps/chat-bff/',
    'ml': 'apps/ml/',
}

GLOBAL_PATHS = ('.dockerignore',)
CI_POLICY_PATHS = ('.github/workflows/ci.yml', '.codex/harness/verification_policy.py')
INFRA_PATHS = ('infra/', 'docs/INFRA_AND_ENV.md') + GLOBAL_PATHS
DEPENDENTS = {
    'libs/rtms-ingest-core/': ('backend',),
    'libs/security-jwt-core/': ('backend', 'admin-service', 'user-service', 'chat-bff'),
    'libs/user-auth-contract/': ('user-service', 'chat-bff'),
    'tools/eslint/': ('frontend', 'admin-web'),
    '.nvmrc': ('frontend', 'admin-web'),
    'docs/API_CONTRACT.md': ('backend', 'frontend'),
    'docs/CHATBOT_API_CONTRACT.md': ('ai', 'chat-bff'),
    'docs/fixtures/chatbot-safe-final-v1.json': ('frontend', 'ai', 'chat-bff'),
    'apps/user/service/': ('user-service', 'chat-bff'),
    'apps/source-data/src/main/resources/db/migration/coordinate-source/': ('backend',),
    'docs/USER_SERVICE_PLAN.md': ('user-service', 'chat-bff'),
    'docs/AI_SERVICE_PLAN.md': ('ai', 'chat-bff'),
    'docs/adr/0001-evidence-grounded-chatbot-and-browser-memory.md': ('ai', 'chat-bff'),
    'docs/CHATBOT_CAPABILITY_REGISTRY.md': ('ai',),
    'docs/CHATBOT_DATA_SOURCES.md': ('ai',),
    'docs/DATA_STORAGE.md': ('backend', 'source-data'),
    'docs/INFRA_AND_ENV.md': ('backend', 'source-data', 'user-service', 'chat-bff', 'ai'),
    'infra/postgres/': ('backend',),
    'infra/docker-compose.local.yml': ('backend', 'source-data', 'user-service', 'chat-bff', 'ai', 'ml'),
    'settings.gradle': ('backend',),
    'build.gradle': ('backend',),
    'gradle.properties': ('backend',),
    'gradle/': ('backend',),
}
DEPENDENTS.update({path: tuple(SURFACES) for path in GLOBAL_PATHS})


def path_matches(path: str, prefix: str) -> bool:
    return path.startswith(prefix) if prefix.endswith('/') else path == prefix


def surfaces_for_paths(paths) -> tuple[str, ...]:
    selected = set()
    for path in paths:
        for name, prefix in SURFACES.items():
            if path.startswith(prefix):
                selected.add(name)
        for prefix, consumers in DEPENDENTS.items():
            if path_matches(path, prefix):
                selected.update(consumers)
    return tuple(name for name in SURFACES if name in selected)


def github_flags(paths, *, manual=False) -> dict[str, str]:
    paths = tuple(paths)
    # CI policy edits still exercise every job remotely. Local verification of
    # tooling alone uses the workflow tests, without rebuilding unrelated apps.
    all_gates = manual or any(path in GLOBAL_PATHS + CI_POLICY_PATHS for path in paths)
    selected = set(SURFACES) if all_gates else set(surfaces_for_paths(paths))
    flags = {name.replace('-', '_') + '_changed': str(name in selected).lower()
             for name in SURFACES}
    flags['infra_changed'] = str(all_gates or any(
        path_matches(path, prefix) for path in paths for prefix in INFRA_PATHS
    )).lower()
    return flags


def main() -> None:
    parser = argparse.ArgumentParser(description='변경 경로별 GitHub Actions 서비스 실행 플래그 출력')
    parser.add_argument('paths', nargs='*', help='변경 경로; 생략하면 stdin에서 한 줄씩 읽음')
    parser.add_argument('--manual', action='store_true', help='모든 서비스 검증 선택')
    args = parser.parse_args()
    paths = args.paths if args.paths or args.manual else sys.stdin.read().splitlines()
    for name, value in github_flags(paths, manual=args.manual).items():
        print(f'{name}={value}')


if __name__ == '__main__':
    main()
