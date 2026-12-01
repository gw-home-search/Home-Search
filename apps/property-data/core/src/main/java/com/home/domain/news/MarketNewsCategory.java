package com.home.domain.news;

public enum MarketNewsCategory {
    ALL,
    POLICY,
    FINANCE_LOAN,
    SUPPLY_SALE,
    REDEVELOPMENT,
    TRANSACTION_PRICE,
    TRANSPORT_DEVELOPMENT;

    public boolean isStoredCategory() {
        return this != ALL;
    }
}
