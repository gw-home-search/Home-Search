# AI reference contract docs

`asciidoc/`에서 원천별 정규화·라이선스 정책과 수집 운영 경계를 읽는다.
실행 설정의 기준은 `../config/reference_sources.toml`, 공개 응답의 기준은
`../../../docs/CHATBOT_API_CONTRACT.md`다. 별도 문서 생성·해시·HTML 빌드 단계는 없다.

```bash
ops/run-local-reference-inspection.sh status
ops/run-local-reference-inspection.sh audit --source edu.academy-registry --limit 3
```

inspection wrapper는 local runtime role의 read-only status/audit를 실행한다.
