package com.home.domain.complex.metadata;

/**
 * ODC 전용 PNU prefix 별칭의 운영 승인 상태다.
 */
public enum OdcloudPnuAliasStatus {
    PENDING,
    APPROVED,
    DISABLED;

    public boolean isUsable() {
        return this == APPROVED;
    }
}
