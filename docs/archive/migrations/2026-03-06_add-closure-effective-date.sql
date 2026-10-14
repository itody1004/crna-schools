BEGIN;

ALTER TABLE IF EXISTS req.accreditation_current
  ADD COLUMN IF NOT EXISTS closure_effective_raw TEXT NULL,
  ADD COLUMN IF NOT EXISTS closure_effective_date DATE NULL;

CREATE INDEX IF NOT EXISTS idx_req_accreditation_closure_effective_date
  ON req.accreditation_current (closure_effective_date);

COMMIT;
