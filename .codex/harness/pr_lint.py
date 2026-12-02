#!/usr/bin/env python3
"""Reject unsafe changed paths; CI jobs run application checks."""

from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]


def forbidden_path(path: str) -> str | None:
    parts = path.strip('/').split('/')
    basename = parts[-1].lower()
    if basename.startswith('.env'):
        return '.env* 파일은 금지됩니다'
    if 'node_modules' in parts:
        return 'node_modules output은 금지됩니다'
    if {'build', 'dist', 'target', 'coverage', '.gradle', '.vite', '.next', 'out'}.intersection(parts):
        return 'build output 경로는 금지됩니다'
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
    ]
    cache = ROOT / '.cache'
    cache.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='pr-lint-', dir=cache) as directory:
        changed = Path(directory) / 'changed.nul'
        for paths, expected in ((['docs/AGENT_WORKFLOW.md'], 0), (['.env.local'], 1)):
            changed.write_bytes(b'\0'.join(path.encode() for path in paths))
            result = subprocess.run([
                sys.executable, str(Path(__file__).resolve()), '--changed-files-nul', str(changed),
            ], capture_output=True, text=True, check=False)
            checks.append(result.returncode == expected and 'Traceback' not in result.stderr)
    if all(checks):
        print('self-test passed: pr_lint')
        return 0
    print(f'self-test failed: pr_lint cases {[index for index, passed in enumerate(checks) if not passed]}', file=sys.stderr)
    return 1


def main() -> int:
    parser = argparse.ArgumentParser(description='변경 파일의 민감정보·생성물 경로 점검')
    parser.add_argument('--changed-files-nul')
    parser.add_argument('--self-test', action='store_true')
    args = parser.parse_args()
    if args.self_test:
        return run_self_test()
    if not args.changed_files_nul:
        parser.error('--changed-files-nul을 지정하세요.')
    try:
        paths = [path.decode() for path in Path(args.changed_files_nul).read_bytes().split(b'\0') if path]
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
