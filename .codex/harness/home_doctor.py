#!/usr/bin/env python3
"""Read-only checks for a fresh clone; never installs tools or grants trust."""

from pathlib import Path
import argparse
import json
import shutil
import subprocess
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[2]
REQUIRED_FILES = (
    'AGENTS.md', 'docs/README.md', 'docs/AGENT_WORKFLOW.md',
    '.codex/config.toml', '.codex/hooks.json',
    '.codex/hooks/hook_common.py', '.codex/hooks/pre_tool_use_policy.py',
    '.codex/harness/home', '.codex/harness/home_flow.py', '.codex/harness/home_pr.py',
    '.codex/harness/home_plan.py', '.codex/harness/home_report.py',
    '.codex/harness/pr_context.py', '.codex/harness/pr_evidence.py',
    '.codex/harness/pr_lint.py', '.codex/harness/verification_policy.py',
    '.codex/harness/skill_routing.py', '.codex/harness/worklog_sync.py',
    '.codex/harness/worklog.toml',
)


def inspect_checkout(root=ROOT, *, cli=False, publish=False):
    checks = []

    def record(name, ok, detail):
        checks.append({'name': name, 'status': 'pass' if ok else 'fail', 'detail': detail})

    record('Python', sys.version_info >= (3, 11), 'Python 3.11 이상 필요')
    git = shutil.which('git')
    record('Git', bool(git), 'git이 PATH에 있어야 합니다')
    if git:
        try:
            result = subprocess.run([git, '-C', str(root), 'rev-parse', '--show-toplevel'],
                                    capture_output=True, text=True, timeout=5, check=False)
            ok = result.returncode == 0 and Path(result.stdout.strip()).resolve() == root.resolve()
        except (OSError, subprocess.TimeoutExpired):
            ok = False
        record('checkout', ok, str(root))
    missing = [name for name in REQUIRED_FILES if not (root / name).is_file()]
    record('공유 설정 파일', not missing, ', '.join(missing) if missing else '필수 파일 확인')
    missing_skills = [name for name in ('planning', 'tdd', 'systematic-debugging', 'code-review', 'security-audit')
                      if not (root / '.agents/skills' / name / 'SKILL.md').is_file()]
    record('스킬', not missing_skills, ', '.join(missing_skills) if missing_skills else '프로젝트 스킬 확인')
    try:
        tomllib.loads((root / '.codex/config.toml').read_text())
        hooks = json.loads((root / '.codex/hooks.json').read_text())['hooks']
        valid = isinstance(hooks, dict) and bool(hooks.get('PreToolUse'))
    except (OSError, ValueError, KeyError, TypeError):
        valid = False
    record('설정 구문', valid, 'TOML/JSON과 필수 훅 이벤트 확인; 실제 Codex 로딩은 별도 확인')
    if cli or publish:
        record('Codex CLI', bool(shutil.which('codex')), 'codex 설치 후 로그인 필요')
    if publish:
        record('GitHub CLI', bool(shutil.which('gh')), 'gh 설치 후 gh auth login 필요')
    return {
        'status': 'Pass' if all(row['status'] == 'pass' for row in checks) else 'Fail',
        'root': str(root), 'checks': checks,
        'manual_checks': [
            'Codex에서 이 checkout을 열고 프로젝트 신뢰 및 /hooks 검토를 완료하세요.',
            '로그인·훅 신뢰·앱 실행 도구·서비스 연결: not run. docs/AGENT_WORKFLOW.md를 확인하세요.',
        ],
    }


def run_doctor(*, cli=False, publish=False, as_json=False):
    result = inspect_checkout(cli=cli, publish=publish)
    if as_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"로컬 설정 점검: {result['status']}\n저장소: {result['root']}")
        for check in result['checks']:
            print(f"- {check['status']}: {check['name']} — {check['detail']}")
        for note in result['manual_checks']:
            print(f'- {note}')
    return 0 if result['status'] == 'Pass' else 1


def add_arguments(parser):
    parser.add_argument('--cli', action='store_true', help='자동 작업에 필요한 Codex CLI 확인')
    parser.add_argument('--publish', action='store_true', help='원격 발행 도구 존재 확인 (발행하지 않음)')
    parser.add_argument('--json', action='store_true')


def main(argv=None):
    parser = argparse.ArgumentParser(description='clone 후 로컬 파일·도구 점검 (설치/설정 변경 없음)')
    add_arguments(parser)
    args = parser.parse_args(argv)
    return run_doctor(cli=args.cli, publish=args.publish, as_json=args.json)
