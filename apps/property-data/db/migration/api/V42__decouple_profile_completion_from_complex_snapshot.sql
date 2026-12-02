SET LOCAL lock_timeout = '5s';

-- Preserve historical hashes; projection completion depends on its own writes.
ALTER TABLE public.building_register_profile_projection_run
    DROP CONSTRAINT ck_brpprj_completion,
    ADD CONSTRAINT ck_brpprj_completion CHECK (
        (status='COMPLETED' AND completed_at IS NOT NULL AND failure_reason IS NULL)
        OR (status='FAILED' AND completed_at IS NULL AND failure_reason IS NOT NULL)
        OR (status='RUNNING' AND completed_at IS NULL AND failure_reason IS NULL)
    );
