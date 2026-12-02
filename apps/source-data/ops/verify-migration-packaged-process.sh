#!/usr/bin/env bash
set -Eeuo pipefail

OPS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WRAPPER="${OPS_DIR}/run-migration-jar.sh"
MIGRATION_JAR="${SOURCE_DATA_MIGRATION_JAR:-}"

expect_exit_code() {
  local expected="$1"; shift
  local actual
  set +e; "$@"; actual="$?"; set -e
  if [[ "${actual}" -ne "${expected}" ]]; then
    echo "ERROR: expected exit code ${expected}, got ${actual}: $*" >&2
    exit 1
  fi
}

if [[ "$#" -ne 0 || -z "${MIGRATION_JAR}" || ! -f "${MIGRATION_JAR}" ]]; then
  echo "Usage: SOURCE_DATA_MIGRATION_JAR=/absolute/source-data-migration.jar $0" >&2
  exit 2
fi

temp_dir="$(mktemp -d)"; trap 'rm -rf "${temp_dir}"' EXIT
expect_exit_code 2 env SOURCE_DATA_MIGRATION_JAR="${MIGRATION_JAR}" "${WRAPPER}" --operation=unknown \
  > "${temp_dir}/argument-error.log" 2>&1
expect_exit_code 1 env SOURCE_DATA_MIGRATION_JAR="${MIGRATION_JAR}" \
  SOURCE_DATA_DB_JDBC_URL=jdbc:postgresql://127.0.0.1:1/home_search_coordinate_source \
  SOURCE_DATA_DB_USERNAME=packaged_smoke SOURCE_DATA_DB_PASSWORD=packaged_smoke \
  "${WRAPPER}" --operation=info > "${temp_dir}/application-error.log" 2>&1
echo "packaged-process smoke passed: argument=2 application=1"
