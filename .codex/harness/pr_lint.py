#!/usr/bin/env python3
"""Reject unsafe changed paths; CI jobs run application checks."""

from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import sys


def forbidden_path(path: str) -> str | None:
    parts = path.strip('/').split('/')
    basename = parts[-1].lower()
    if basename.startswith('.env'):
        return '.env* 파일은 금지됩니다'
    if 'node_modules' in parts:
        return 'node_modules output은 금지됩니다'
    if {'build', 'dist', 'target', 'coverage', '.gradle', '.vite', '.next', '.terraform', 'out'}.intersection(parts):
        return 'build output 경로는 금지됩니다'
    if basename.endswith(('.tfvars', '.tfvars.json', '.tfstate', '.tfplan')) or '.tfstate.' in basename:
        return 'Terraform 로컬 입력·상태·plan 파일은 금지됩니다'
    secret_tokens = (
        'secret', 'password', 'passwd', 'credential', 'private_key', 'private-key',
        'id_rsa', 'id_dsa', 'id_ed25519', 'service-account', 'apikey', 'api-key',
        '.pem', '.p12', '.key', '.keystore',
    )
    source_names = {'externalapicredentialproperties.java', 'externalapicredentialpropertiestest.java'}
    if (any(token in basename for token in secret_tokens)
            and not basename.endswith('passwordsource.java') and basename not in source_names):
        return 'secret으로 보이는 파일명은 금지됩니다'
    return None


def check_paths(paths) -> list[str]:
    return [f'{path}: {reason}' for path in paths if (reason := forbidden_path(path))]


def run_self_test() -> int:
    checks = [
        not check_paths(['apps/property-data/EnvPasswordSource.java', 'apps/property-data/ExternalApiCredentialProperties.java']),
        all(check_paths([path]) for path in ('.env.local', 'apps/web/dist/app.js', 'client-credential.json', 'id_rsa')),
        not check_paths(['infra/terraform/local.tfvars.example',
                         'infra/terraform/local.tfvars.json.example',
                         'infra/terraform/.terraform.lock.hcl']),
        all(check_paths([path]) for path in (
            'infra/terraform/local.tfvars', 'infra/terraform/local.auto.tfvars.json',
            'infra/terraform/terraform.tfstate', 'infra/terraform/terraform.tfstate.backup',
            'infra/terraform/release.tfplan', 'infra/terraform/.terraform/providers/example',
        )),
    ]
    for paths, expected in ((['docs/AGENT_WORKFLOW.md'], 0), (['.env.local'], 1),
                            (['infra/terraform/local.auto.tfvars.json'], 1)):
        result = subprocess.run(
            [sys.executable, str(Path(__file__).resolve())],
            input=b'\0'.join(path.encode() for path in paths),
            capture_output=True, check=False,
        )
        checks.append(result.returncode == expected and b'Traceback' not in result.stderr)
    if all(checks):
        print('self-test passed: pr_lint')
        return 0
    print(f'self-test failed: pr_lint cases {[index for index, passed in enumerate(checks) if not passed]}', file=sys.stderr)
    return 1


def main() -> int:
    parser = argparse.ArgumentParser(description='변경 파일의 민감정보·생성물 경로 점검')
    parser.add_argument('--self-test', action='store_true')
    args = parser.parse_args()
    if args.self_test:
        return run_self_test()
    if sys.stdin.isatty():
        parser.error('NUL로 구분한 변경 파일 목록을 표준입력으로 전달하세요.')
    try:
        paths = [path.decode() for path in sys.stdin.buffer.read().split(b'\0') if path]
        errors = check_paths(paths)
    except (OSError, ValueError) as exc:
        print(f'pr-lint 입력 읽기 실패: {exc}', file=sys.stderr)
        return 2
    for error in errors:
        escaped = error.replace('%', '%25').replace('\r', '%0D').replace('\n', '%0A')
        print(f'::error title=pr-lint::{escaped}', file=sys.stderr)
    if errors:
        return 1
    print('pr-lint 통과')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
