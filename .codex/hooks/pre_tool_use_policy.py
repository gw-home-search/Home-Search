#!/usr/bin/env python3
"""Minimal Home Search PreToolUse guard.

This hook blocks only deterministic hazards. It does not review code, run
tests, or replace Home Search skills/subagents.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import re
import shlex
import sys
from pathlib import Path
from typing import Any

from hook_common import (
    FALLBACK_REPO_ROOT,
    load_payload,
    payload_cwd,
    repo_root_from_payload,
)


BUILD_OUTPUT_PARTS = {
    ".gradle",
    ".next",
    ".vite",
    "build",
    "coverage",
    "dist",
    "node_modules",
    "out",
    "target",
}

READ_ONLY_GIT_SUBCOMMANDS = {
    "branch",
    "diff",
    "grep",
    "log",
    "ls-files",
    "rev-parse",
    "show",
    "status",
}

MUTATION_COMMANDS = {
    "chmod",
    "chown",
    "cp",
    "install",
    "ln",
    "mkdir",
    "mv",
    "perl",
    "python",
    "python3",
    "rm",
    "rmdir",
    "ruby",
    "sed",
    "tee",
    "touch",
    "truncate",
}

SECRET_PATH_RE = re.compile(
    r"(^|/)(\.env(?:\..*)?|[^/\s]*(?:secret|credential|token)[^/\s]*|[^/\s]*\.(?:pem|key))$",
    re.IGNORECASE,
)
SOURCE_CODE_SUFFIXES = {".java", ".kt", ".py", ".js", ".jsx", ".ts", ".tsx", ".gradle"}


def deny(reason: str) -> None:
    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": reason,
                }
            },
            ensure_ascii=False,
        )
    )
    raise SystemExit(0)


def as_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    return json.dumps(value, sort_keys=True)


def tool_input(payload: dict[str, Any]) -> dict[str, Any]:
    candidate = payload.get("tool_input") or payload.get("toolInput") or payload.get("input")
    return candidate if isinstance(candidate, dict) else {}


def collect_values(value: Any, keys: set[str]) -> list[str]:
    found: list[str] = []
    if isinstance(value, dict):
        for key, item in value.items():
            if key in keys and item is not None:
                found.append(as_text(item))
            found.extend(collect_values(item, keys))
    elif isinstance(value, list):
        for item in value:
            found.extend(collect_values(item, keys))
    return found


def command_from_payload(payload: dict[str, Any]) -> str:
    data = tool_input(payload)
    for key in ("command", "cmd", "script"):
        if isinstance(data.get(key), str):
            return data[key]
    commands = collect_values(data, {"command", "cmd"})
    return commands[0] if commands else ""


def shell_words(command: str) -> list[str]:
    try:
        return shlex.split(command, posix=True)
    except ValueError:
        return command.split()


def unwrap_shell(command: str) -> list[str]:
    commands = [command]
    words = shell_words(command)
    if len(words) >= 3 and Path(words[0]).name in {"bash", "sh", "zsh"}:
        for idx, word in enumerate(words[:-1]):
            if word in {"-c", "-lc"}:
                commands.append(words[idx + 1])
                break
    return commands


def command_name(words: list[str]) -> str:
    if not words:
        return ""
    return Path(words[0]).name


def looks_like_path(token: str) -> bool:
    if token.startswith("."):
        return token.startswith(("./", "../")) or bool(
            re.fullmatch(r"\.[a-zA-Z0-9][a-zA-Z0-9._-]*", token)
        )
    return (
        "/" in token
        or token.endswith((".md", ".toml", ".json", ".py", ".java", ".ts", ".tsx", ".js", ".jsx"))
    )


def normalize_path(raw_path: str, cwd: Path, repo_root: Path) -> str | None:
    cleaned = raw_path.strip("'\"")
    cleaned = cleaned.lstrip("([{ ").rstrip(",;)]} ")
    if not cleaned or cleaned.startswith("-"):
        return None
    if "://" in cleaned:
        return None
    path = Path(cleaned)
    if not path.is_absolute():
        path = cwd / path
    try:
        resolved = path.resolve(strict=False)
    except OSError:
        return None
    try:
        return resolved.relative_to(repo_root.resolve(strict=False)).as_posix()
    except ValueError:
        return resolved.as_posix()


def paths_from_command(command: str, cwd: Path, repo_root: Path) -> set[str]:
    if command.lstrip().startswith("*** Begin Patch"):
        return paths_from_patch_text(command, cwd, repo_root)
    paths: set[str] = set()
    for cmd in unwrap_shell(command):
        for token in shell_words(cmd):
            if looks_like_path(token):
                normalized = normalize_path(token, cwd, repo_root)
                if normalized:
                    paths.add(normalized)
    return paths


def paths_from_patch_text(text: str, cwd: Path, repo_root: Path) -> set[str]:
    paths: set[str] = set()
    for line in text.splitlines():
        match = re.match(r"\*\*\* (?:Add|Update|Delete) File: (.+)$", line.strip())
        if not match:
            continue
        normalized = normalize_path(match.group(1), cwd, repo_root)
        if normalized:
            paths.add(normalized)
    return paths


def paths_from_payload(payload: dict[str, Any], cwd: Path, repo_root: Path) -> set[str]:
    paths = set()
    data = tool_input(payload)
    raw_tool_input = payload.get("tool_input") or payload.get("toolInput") or payload.get("input")
    for raw_path in collect_values(
        data,
        {"file", "file_path", "path", "target", "target_path", "source", "destination"},
    ):
        normalized = normalize_path(raw_path, cwd, repo_root)
        if normalized:
            paths.add(normalized)
    command = command_from_payload(payload)
    if command:
        paths.update(paths_from_command(command, cwd, repo_root))
    if isinstance(raw_tool_input, str):
        paths.update(paths_from_patch_text(raw_tool_input, cwd, repo_root))
    paths.update(paths_from_patch_text(as_text(payload), cwd, repo_root))
    return paths


def is_secret_path(path: str) -> bool:
    if Path(path).suffix.lower() in SOURCE_CODE_SUFFIXES:
        return False
    return bool(SECRET_PATH_RE.search(path))


def is_build_output(path: str) -> bool:
    return any(part in BUILD_OUTPUT_PARTS for part in Path(path).parts)


def is_external_reference_path(path: str) -> bool:
    """Check a canonical path returned by normalize_path against read-only roots."""
    candidate = Path(path)
    if not candidate.is_absolute():
        return False
    # Known reference names remain read-only regardless of the local username.
    if {"home-server", "home-client", "saved-ai-exam"}.intersection(candidate.parts):
        return True
    for key in ("HOME_SEARCH_SOURCE_BACKEND", "HOME_SEARCH_SOURCE_FRONTEND", "HOME_SEARCH_AI_REFERENCE"):
        configured = os.environ.get(key)
        if configured:
            root = Path(configured).expanduser().resolve(strict=False)
            if candidate.is_relative_to(root):
                return True
    return False


def command_is_mutation(command: str) -> bool:
    if not command:
        return False
    if re.search(r"(^|[;&|]\s*)cat\b[^;&|]*>", command):
        return True
    for cmd in unwrap_shell(command):
        words = shell_words(cmd)
        name = command_name(words)
        if name in MUTATION_COMMANDS:
            if name == "sed" and not any(word.startswith("-i") for word in words[1:]):
                continue
            return True
        if name == "git" and len(words) > 1 and words[1] not in READ_ONLY_GIT_SUBCOMMANDS:
            return True
    return False


def check_dangerous_command(command: str) -> None:
    commands = unwrap_shell(command)
    for cmd in commands:
        words = shell_words(cmd)
        lowered = " ".join(words).lower()
        if any(Path(word).name == "sudo" for word in words):
            deny("sudo 차단: Home Search hook은 privileged command를 허용하지 않습니다.")
        if re.search(r"(^|\s)git\s+reset\s+--hard(\s|$)", lowered):
            deny("git reset --hard 차단: destructive history/worktree reset은 허용하지 않습니다.")
        if re.search(r"(^|\s)git\s+clean\s+-[a-z]*f[a-z]*d[a-z]*(\s|$)", lowered):
            deny("git clean -fd/-df 차단: destructive untracked-file cleanup은 허용하지 않습니다.")
        for idx, word in enumerate(words):
            if Path(word).name != "rm":
                continue
            flags = "".join(w[1:] for w in words[idx + 1 :] if w.startswith("-"))
            if "r" in flags and "f" in flags:
                deny("rm -rf 차단: destructive recursive deletion은 허용하지 않습니다.")


def check_payload(
    payload: dict[str, Any],
    *,
    repo_root: Path | None = None,
) -> None:
    cwd = payload_cwd(payload)
    root = repo_root or repo_root_from_payload(payload)
    data = tool_input(payload)
    tool_name = as_text(payload.get("tool_name") or payload.get("toolName"))
    command = command_from_payload(payload)
    paths = paths_from_payload(payload, cwd, root)

    if command:
        check_dangerous_command(command)

    for path in paths:
        if is_secret_path(path):
            deny(f"secrets/env 접근 차단: {path}")

    is_mutation = command_is_mutation(command)
    if tool_name and re.search(r"apply_patch|write|edit|fs\.write", tool_name, re.IGNORECASE):
        is_mutation = True
    raw_tool_input = payload.get("tool_input") or payload.get("toolInput") or payload.get("input")
    if isinstance(raw_tool_input, str) and paths_from_patch_text(raw_tool_input, cwd, root):
        is_mutation = True
    if paths_from_patch_text(as_text(payload), cwd, root):
        is_mutation = True
    if data and not command and paths:
        is_mutation = True

    if not is_mutation:
        return

    for path in paths:
        if is_external_reference_path(path):
            deny(f"read-only reference 변경 차단: {path}")
        if is_build_output(path):
            deny(f"build output 변경 차단: {path}")


def denied_output(
    payload: dict[str, Any],
    *,
    repo_root: Path | None = None,
) -> str:
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        try:
            check_payload(payload, repo_root=repo_root)
        except SystemExit:
            return output.getvalue()
    return ""


def patch_payload(cwd: Path, path: str) -> dict[str, Any]:
    return {
        "cwd": str(cwd),
        "tool_name": "apply_patch",
        "tool_input": f"*** Begin Patch\n*** Update File: {path}\n@@\n-old\n+new\n*** End Patch\n",
    }


def run_self_test() -> int:
    backend_root = Path("/tmp/home-search-api-work")
    frontend_root = Path("/tmp/home-search-web-work")

    tests = [
        (
            "Java fluent token methods are not treated as secret paths",
            lambda: not paths_from_command(
                "builder.id(request.tokenId()).parseSignedClaims(token);",
                FALLBACK_REPO_ROOT,
                FALLBACK_REPO_ROOT,
            ),
        ),
        (
            "apply patch content is not treated as a path list",
            lambda: paths_from_command(
                "*** Begin Patch\n*** Update File: infra/docker-compose.local.yml\n@@\n+ volume:/root/.gradle\n*** End Patch",
                FALLBACK_REPO_ROOT,
                FALLBACK_REPO_ROOT,
            ) == {"infra/docker-compose.local.yml"},
        ),
        (
            "real env paths remain denied",
            lambda: "secrets/env 접근 차단" in denied_output(
                {"cwd": str(FALLBACK_REPO_ROOT), "tool_input": {"cmd": "cat .env.local"}},
                repo_root=FALLBACK_REPO_ROOT,
            ),
        ),
        (
            "token-named Java source remains writable",
            lambda: not denied_output(
                patch_payload(FALLBACK_REPO_ROOT, "apps/admin/service/TokenIssuer.java"),
                repo_root=FALLBACK_REPO_ROOT,
            ),
        ),
        (
            "dangerous rm -rf is denied",
            lambda: "rm -rf 차단" in denied_output(
                {"cwd": str(FALLBACK_REPO_ROOT), "tool_input": {"cmd": "rm -rf apps/property-data/build"}},
                repo_root=FALLBACK_REPO_ROOT,
            ),
        ),
        (
            "api-named checkout allows web edits",
            lambda: not denied_output(
                patch_payload(backend_root, "apps/web/src/App.tsx"),
                repo_root=backend_root,
            ),
        ),
        (
            "web-named checkout allows backend edits",
            lambda: not denied_output(
                patch_payload(frontend_root, "apps/property-data/core/src/main/java/App.java"),
                repo_root=frontend_root,
            ),
        ),
        (
            "API documentation edits do not require an approval form",
            lambda: not denied_output(
                patch_payload(FALLBACK_REPO_ROOT, "docs/API_CONTRACT.md"),
                repo_root=FALLBACK_REPO_ROOT,
            ),
        ),
        (
            "build output mutation is denied",
            lambda: "build output 변경 차단" in denied_output(
                patch_payload(FALLBACK_REPO_ROOT, "apps/property-data/build/generated.txt"),
                repo_root=FALLBACK_REPO_ROOT,
            ),
        ),
        (
            "direct gh pr create does not require a harness wrapper",
            lambda: not denied_output(
                {
                    "cwd": str(FALLBACK_REPO_ROOT),
                    "tool_input": {
                        "cmd": "gh pr create --draft --base main --head feat/x-integration --title '[Fix] x' --body-file /tmp/body.md"
                    },
                },
                repo_root=FALLBACK_REPO_ROOT,
            ),
        ),
    ]

    failed = [name for name, check in tests if not check()]
    if failed:
        print("self-test failed:")
        for name in failed:
            print(f"- {name}")
        return 1
    print("self-test passed: pre_tool_use_policy")
    return 0


def main() -> None:
    check_payload(load_payload())


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        raise SystemExit(run_self_test())
    main()
