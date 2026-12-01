package com.home.application.ingest.trade;

public final class TradeIngestFailureException extends RuntimeException {

    private final IngestResult partialResult;

    public TradeIngestFailureException(IngestResult partialResult, RuntimeException cause) {
        super(cause.getMessage(), cause);
        this.partialResult = partialResult;
    }

    public IngestResult partialResult() {
        return partialResult;
    }

    @Override
    public synchronized RuntimeException getCause() {
        return (RuntimeException) super.getCause();
    }
}
