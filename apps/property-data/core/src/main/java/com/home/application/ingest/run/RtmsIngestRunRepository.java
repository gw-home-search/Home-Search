package com.home.application.ingest.run;

@FunctionalInterface
public interface RtmsIngestRunRepository {

    RtmsIngestRunRecord save(RtmsIngestRunRecord record);
}
