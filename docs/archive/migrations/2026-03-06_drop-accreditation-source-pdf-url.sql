BEGIN;

ALTER TABLE IF EXISTS req.accreditation_current
  DROP COLUMN IF EXISTS source_pdf_url;

COMMIT;
