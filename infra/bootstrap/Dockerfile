FROM cgr.dev/chainguard/wolfi-base:latest@sha256:f451ed0bb366a673c00f8c785c525714aee443096c7e2376b7b98aa0b74c88d7

USER root
RUN apk add --no-cache \
        aws-cli-2 bash ca-certificates jq openssl postgresql-17-client \
    && addgroup -S -g 10001 home-search \
    && adduser -S -D -H -u 10001 -G home-search -s /sbin/nologin home-search

COPY --chown=10001:10001 --chmod=0555 infra/bootstrap/home-search-bootstrap.sh /usr/local/bin/home-search-bootstrap
COPY --chown=10001:10001 infra/migration/data-only-allowlist.json /opt/home-search/infra/migration/data-only-allowlist.json

USER 10001:10001
ENTRYPOINT ["/usr/local/bin/home-search-bootstrap"]
CMD ["secret-bootstrap"]
