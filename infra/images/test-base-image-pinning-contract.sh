#!/usr/bin/env bash
set -Eeuo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
tmp_dir="$(mktemp -d)"
cleanup() { find "${tmp_dir}" -depth -delete 2>/dev/null || true; }
trap cleanup EXIT

printf '%s\n' 'FROM ubuntu' >"${tmp_dir}/Dockerfile"
if BASE_IMAGE_SCAN_ROOTS="${tmp_dir}" "${root}/infra/images/test-base-image-pinning.sh" >/dev/null 2>&1; then
  echo '상태: Fail - tag가 생략된 mutable base image가 통과했습니다.' >&2
  exit 1
fi

printf '%s\n' \
  'FROM ubuntu@sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa AS runtime' \
  'FROM runtime' >"${tmp_dir}/Dockerfile"
BASE_IMAGE_SCAN_ROOTS="${tmp_dir}" "${root}/infra/images/test-base-image-pinning.sh" >/dev/null

printf '%s\n' \
  'ARG BASE=ubuntu@sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa' \
  'FROM ${BASE} AS runtime' 'FROM $BASE' 'FROM runtime' >"${tmp_dir}/Dockerfile"
BASE_IMAGE_SCAN_ROOTS="${tmp_dir}" "${root}/infra/images/test-base-image-pinning.sh" >/dev/null

for declaration in 'ARG BASE=ubuntu:latest' 'ARG BASE'; do
  printf '%s\n' "${declaration}" 'FROM ${BASE}' >"${tmp_dir}/Dockerfile"
  if BASE_IMAGE_SCAN_ROOTS="${tmp_dir}" "${root}/infra/images/test-base-image-pinning.sh" >/dev/null 2>&1; then
    echo '상태: Fail - 고정된 digest가 없는 ARG base image가 통과했습니다.' >&2
    exit 1
  fi
done

echo '상태: Pass - mutable image 차단, global ARG digest와 internal stage 허용을 확인했습니다.'
