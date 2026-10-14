BEGIN;

UPDATE core.programs
SET
  crna_lifecycle_status = 'active',
  status_reason = NULL
WHERE crna_lifecycle_status IN ('inactive', 'unknown');

ALTER TABLE core.programs
DROP CONSTRAINT IF EXISTS core_programs_crna_lifecycle_status_check;

ALTER TABLE core.programs
ADD CONSTRAINT core_programs_crna_lifecycle_status_check
CHECK (crna_lifecycle_status IN ('active', 'inactive', 'closing_announced'));

ALTER TABLE core.programs
ALTER COLUMN crna_lifecycle_status SET DEFAULT 'active';

COMMIT;
