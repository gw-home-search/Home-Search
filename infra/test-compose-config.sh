#!/usr/bin/env bash
set -euo pipefail

HOME_SEARCH_DB_PASSWORD=compose-validation \
PROPERTY_MIGRATOR_DB_PASSWORD=compose-validation \
USER_RUNTIME_DB_PASSWORD=compose-validation \
USER_MIGRATOR_DB_PASSWORD=compose-validation \
AI_DATA_RUNTIME_DB_PASSWORD=compose-validation \
AI_DATA_MIGRATOR_DB_PASSWORD=compose-validation \
AI_DATA_IMPORTER_DB_PASSWORD=compose-validation \
AI_PROPERTY_READER_DB_PASSWORD=compose-validation \
HOME_AI_MINIO_ROOT_USER=compose-validation-root \
HOME_AI_MINIO_ROOT_PASSWORD=compose-validation-root-password \
HOME_AI_RAW_S3_BUCKET=compose-validation-raw \
AWS_ACCESS_KEY_ID=compose-validation-importer \
AWS_SECRET_ACCESS_KEY=compose-validation-importer-password \
HOME_SEARCH_PROPERTY_LOCAL_ENV_FILE=/dev/null \
HOME_SEARCH_API_ENV_FILE=../apps/property-data/ops/local-runtime.override.env.example \
HOME_SEARCH_WEB_LOCAL_ENV_FILE=/dev/null \
HOME_SEARCH_USER_LOCAL_ENV_FILE=/dev/null \
docker compose --env-file /dev/null --profile tools --profile events -f infra/docker-compose.local.yml config --format json | python3 -I -c '
import json
import sys

services = json.load(sys.stdin)["services"]
for name in ("redis", "prometheus", "grafana", "loki", "alloy", "redpanda"):
    ports = services[name].get("ports", [])
    assert ports and all(port.get("host_ip") == "127.0.0.1" for port in ports), (
        f"{name}: local port는 loopback에만 노출해야 합니다."
    )

api_env = services["api"]["environment"]
for key in ("NAVER_NEWS_API_KEY_ID", "NAVER_NEWS_API_KEY", "HOME_NEWS_NAVER_CLIENT_ID", "HOME_NEWS_NAVER_CLIENT_SECRET"):
    assert api_env.get(key) == "", f"api: {key}는 batch에만 전달해야 합니다."
assert not any(key.startswith("SPRING_FLYWAY_") for key in api_env), "api: Flyway override를 허용하지 않습니다."
assert api_env["COORDINATE_SOURCE_DB_READ_ONLY"] == "true", "api: coordinate source는 read-only여야 합니다."
assert api_env["COORDINATE_SOURCE_DB_JDBC_URL"] != api_env["DB_JDBC_URL"], "api: 운영 DB와 coordinate source를 분리해야 합니다."

batch = services["property-batch"]
assert "tools" in batch.get("profiles", []), "property-batch: 명시적으로 실행하는 tools profile이어야 합니다."
assert batch.get("restart", "no") == "no", "property-batch: one-shot job을 자동 재시작하면 안 됩니다."
for name, jar in (("api", "property-data-api.jar"), ("property-batch", "property-data-batch.jar")):
    assert any(mount["target"] == f"/source/{jar}" and mount.get("read_only") for mount in services[name]["volumes"]), (
        f"{name}: 실행 JAR 입력은 read-only로 연결해야 합니다."
    )
for name in ("redpanda", "event-topics", "property-event-relay", "user-insight-worker"):
    assert "events" in services[name].get("profiles", []), f"{name}: events profile로 명시적으로 실행해야 합니다."
for name in ("property-event-relay", "user-insight-worker"):
    assert services[name]["depends_on"]["event-topics"]["condition"] == "service_completed_successfully", (
        f"{name}: topic 준비 완료 후 기동해야 합니다."
    )
'

printf '상태: Pass - local compose 필수 변수, interpolation, runtime 격리를 확인했습니다.\n'
