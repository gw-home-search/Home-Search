#!/usr/bin/env python3
"""Single registry for local service checks, ownership, and canonical inputs.

This module selects checks; it never executes commands or reads environment values.
The CLI emits reviewable requirements for any changed repository path.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import shlex
import sys

ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Check:
    cwd: str
    argv: tuple[str, ...]

    @property
    def command(self) -> str:
        command = shlex.join(self.argv)
        return command if self.cwd == '.' else f'cd {self.cwd} && {command}'


@dataclass(frozen=True)
class Surface:
    path: str
    checks: tuple[Check, ...]
    docs: tuple[str, ...]
    contract: bool = False


def gradle(path: str, task: str) -> tuple[Check, ...]:
    return (Check(path, ('./gradlew', task)),)


def web(path: str) -> tuple[Check, ...]:
    return tuple(Check(path, ('npm', 'run', name)) for name in ('lint', 'test', 'build'))


SURFACES = {
    'backend': Surface('apps/property-data/', gradle('apps/property-data', 'backendQualityCheck'), ('docs/ARCHITECTURE.md', 'docs/DATA_STORAGE.md', 'docs/API_CONTRACT.md', 'apps/property-data/AGENTS.md', 'apps/property-data/CONTEXT.md'), True),
    'frontend': Surface('apps/web/', web('apps/web'), ('docs/API_CONTRACT.md', 'docs/MAP_DISPLAY_FLOW.md', 'docs/UI_UX_MIGRATION.md', 'apps/web/AGENTS.md', 'apps/web/CONTEXT.md'), True),
    'user-service': Surface('apps/user/service/', gradle('apps/user/service', 'userServiceQualityCheck'), ('docs/USER_SERVICE_PLAN.md', 'docs/API_CONTRACT.md'), True),
    'admin-service': Surface('apps/admin/service/', gradle('apps/admin/service', 'adminServiceQualityCheck'), ('docs/ARCHITECTURE.md', 'docs/API_CONTRACT.md'), True),
    'admin-web': Surface('apps/admin/web/', web('apps/admin/web'), ('docs/ARCHITECTURE.md', 'docs/API_CONTRACT.md'), True),
    'source-data': Surface('apps/source-data/', gradle('apps/source-data', 'sourceDataQualityCheck'), ('docs/COORDINATE_SOURCE_STRATEGY.md', 'docs/DATA_STORAGE.md')),
    'ai': Surface('apps/ai/', (Check('apps/ai', ('uv', 'run', 'pytest')),), ('docs/AI_SERVICE_PLAN.md', 'docs/CHATBOT_API_CONTRACT.md', 'docs/CHATBOT_CAPABILITY_REGISTRY.md'), True),
    'chat-bff': Surface('apps/chat-bff/', gradle('apps/chat-bff', 'chatBffQualityCheck'), ('docs/AI_SERVICE_PLAN.md', 'docs/CHATBOT_API_CONTRACT.md'), True),
    'ml': Surface('apps/ml/', (Check('apps/ml', ('python3', '-m', 'unittest', 'discover', '-s', 'tests', '-v')),), ('docs/INFRA_AND_ENV.md',)),
}

GLOBAL_PATHS = ('.dockerignore',)
CI_POLICY_PATHS = ('.github/workflows/ci.yml', '.codex/harness/verification_policy.py')
INFRA_PATHS = ('infra/', 'docs/INFRA_AND_ENV.md') + GLOBAL_PATHS
DEPENDENTS = {
    'libs/rtms-ingest-core/': ('backend', 'source-data'),
    'libs/security-jwt-core/': ('backend', 'admin-service', 'user-service', 'chat-bff'),
    'libs/user-auth-contract/': ('user-service', 'chat-bff'),
    'tools/eslint/': ('frontend', 'admin-web'),
    'docs/API_CONTRACT.md': ('backend', 'frontend'),
    'docs/CHATBOT_API_CONTRACT.md': ('ai', 'chat-bff'),
    'apps/user/service/': ('user-service', 'chat-bff'),
    'docs/USER_SERVICE_PLAN.md': ('user-service', 'chat-bff'),
    'docs/AI_SERVICE_PLAN.md': ('ai', 'chat-bff'),
    'docs/adr/0001-evidence-grounded-chatbot-and-browser-memory.md': ('ai', 'chat-bff'),
    'docs/CHATBOT_CAPABILITY_REGISTRY.md': ('ai',),
    'docs/CHATBOT_DATA_SOURCES.md': ('ai',),
    'docs/DATA_STORAGE.md': ('backend', 'source-data'),
    'docs/INFRA_AND_ENV.md': ('backend', 'source-data', 'user-service', 'chat-bff', 'ai'),
    'infra/': ('backend',),
    'infra/docker-compose.local.yml': ('backend', 'source-data', 'user-service', 'chat-bff', 'ai', 'ml'),
    'settings.gradle': ('backend',),
    'build.gradle': ('backend',),
    'gradle.properties': ('backend',),
    'gradle/': ('backend',),
}
DEPENDENTS.update({path: tuple(SURFACES) for path in GLOBAL_PATHS})
CLASSIFIER_CHECK = Check('.', ('python3', '.codex/harness/test_workflow_policy.py', 'ChangeClassificationTests'))
CI_POLICY_CHECKS = (CLASSIFIER_CHECK,) + tuple(Check('.', ('bash', path)) for path in (
    '.github/scripts/test-action-pinning.sh',
    '.github/scripts/test-verify-release-eligibility.sh',
))
INFRA_CHECKS = tuple(Check('.', ('bash', path)) for path in (
    'infra/test-compose-config.sh', 'infra/nginx/test-property-public.sh',
    'infra/postgres/verify-service-boundaries.sh',
)) + (CLASSIFIER_CHECK,)
TERRAFORM_ROOTS = ('bootstrap', 'staging', 'production', 'budget-production')
TERRAFORM_FORMAT = Check('.', ('terraform', 'fmt', '-check', '-recursive', 'infra/terraform'))


def terraform_checks(name: str) -> tuple[Check, ...]:
    base = ('terraform', f'-chdir=infra/terraform/{name}')
    return (
        Check('.', base + ('init', '-backend=false', '-input=false')),
        Check('.', base + ('validate',)),
        Check('.', base + ('test',)),
    )


def path_matches(path: str, prefix: str) -> bool:
    return path.startswith(prefix) if prefix.endswith('/') else path == prefix


def surfaces_for_paths(paths) -> tuple[str, ...]:
    selected = set()
    for path in paths:
        for name, surface in SURFACES.items():
            if path.startswith(surface.path):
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


def checks_for_paths(paths) -> tuple[Check, ...]:
    paths = tuple(paths)
    checks = [check for name in surfaces_for_paths(paths) for check in SURFACES[name].checks]
    if any(path_matches(path, prefix) for path in paths for prefix in INFRA_PATHS):
        checks.extend(INFRA_CHECKS)
    if any(path in CI_POLICY_PATHS for path in paths):
        checks.extend(CI_POLICY_CHECKS)
    if any(path.startswith('infra/terraform/') for path in paths):
        checks.append(TERRAFORM_FORMAT)
        shared = any(path.startswith(('infra/terraform/modules/', 'infra/terraform/tests/')) for path in paths)
        for name in TERRAFORM_ROOTS:
            if shared or any(path.startswith(f'infra/terraform/{name}/') for path in paths):
                checks.extend(terraform_checks(name))
    return tuple(dict.fromkeys(checks))


ALL_CHECKS = tuple(dict.fromkeys(
    [check for surface in SURFACES.values() for check in surface.checks]
    + list(INFRA_CHECKS) + list(CI_POLICY_CHECKS) + [TERRAFORM_FORMAT]
    + [check for name in TERRAFORM_ROOTS for check in terraform_checks(name)]
))
COMMAND_PLANS = {check.command: (check.cwd, list(check.argv)) for check in ALL_CHECKS}


def kit_profile() -> dict:
    """Export data only; the portable kit has no runtime dependency on this repo."""
    checks = []
    for name, surface in SURFACES.items():
        paths = [surface.path + '*']
        paths.extend(prefix + '*' if prefix.endswith('/') else prefix
                     for prefix, consumers in DEPENDENTS.items() if name in consumers)
        paths = list(dict.fromkeys(paths))
        for index, check in enumerate(surface.checks, 1):
            checks.append({'id': f'{name}-{index}', 'kind': 'command', 'paths': paths,
                           'cwd': check.cwd, 'argv': list(check.argv), 'timeout_seconds': 3600})
    for index, check in enumerate(INFRA_CHECKS, 1):
        checks.append({'id': f'infra-{index}', 'kind': 'command',
                       'paths': [prefix + '*' if prefix.endswith('/') else prefix for prefix in INFRA_PATHS],
                       'cwd': check.cwd, 'argv': list(check.argv), 'timeout_seconds': 600})
    for index, check in enumerate(CI_POLICY_CHECKS, 1):
        checks.append({'id': f'ci-policy-{index}', 'kind': 'command', 'paths': list(CI_POLICY_PATHS),
                       'cwd': check.cwd, 'argv': list(check.argv), 'timeout_seconds': 60})
    checks.append({'id': 'terraform-format', 'kind': 'command', 'paths': ['infra/terraform/*'],
                   'cwd': '.', 'argv': list(TERRAFORM_FORMAT.argv), 'timeout_seconds': 60})
    for name in TERRAFORM_ROOTS:
        for index, check in enumerate(terraform_checks(name), 1):
            checks.append({'id': f'terraform-{name}-{index}', 'kind': 'command',
                           'paths': [f'infra/terraform/{name}/*', 'infra/terraform/modules/*', 'infra/terraform/tests/*'],
                           'cwd': '.', 'argv': list(check.argv), 'timeout_seconds': 600})
    checks.extend([
        {'id': 'workflow-policy', 'kind': 'command', 'paths': ['.agents/*', '.codex/*'],
         'cwd': '.', 'argv': ['python3', '.codex/harness/test_workflow_policy.py'], 'timeout_seconds': 60},
        {'id': 'review', 'kind': 'manual', 'paths': ['*'],
         'criterion': '정본 계약·데이터 불변식·보안 영향과 해당 CI/runbook의 추가 검증을 확인한다.'},
    ])
    return {'version': 1, 'name': 'home-search', 'change_kind': 'behavior',
            'source': '.codex/harness/verification_policy.py', 'checks': checks}


def main() -> None:
    parser = argparse.ArgumentParser(description='변경 경로별 검증과 정본 문서 조회 (실행 없음)')
    parser.add_argument('paths', nargs='*')
    output = parser.add_mutually_exclusive_group()
    output.add_argument('--export-kit-profile', action='store_true')
    output.add_argument('--github-output', action='store_true', help='GitHub Actions 변경 플래그 출력; 경로가 없으면 stdin 사용')
    parser.add_argument('--manual', action='store_true', help='GitHub Actions의 전체 검증 선택')
    args = parser.parse_args()
    if args.manual and not args.github_output:
        parser.error('--manual은 --github-output과 함께 사용합니다')
    if args.github_output:
        paths = args.paths if args.paths or args.manual else sys.stdin.read().splitlines()
        for name, value in github_flags(paths, manual=args.manual).items():
            print(f'{name}={value}')
        return
    if args.export_kit_profile:
        print(json.dumps(kit_profile(), ensure_ascii=False, indent=2))
        return
    if not args.paths:
        parser.error('변경 경로 또는 --export-kit-profile이 필요합니다')
    names = surfaces_for_paths(args.paths)
    print(json.dumps({
        'surfaces': names,
        'documents': sorted({doc for name in names for doc in SURFACES[name].docs}),
        'commands': [check.command for check in checks_for_paths(args.paths)],
        'limits': '로컬 기본 검증 목록. ML 이미지·live·성능·배포 검증은 해당 CI/runbook을 추가 확인합니다.',
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
