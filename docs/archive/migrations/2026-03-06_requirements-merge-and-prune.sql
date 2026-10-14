BEGIN;

-- 1) Merge req.admission_requirements + req.cert_requirements + req.deadlines
--    into req.program_requirements_current (1:1 with core.programs)
CREATE TABLE IF NOT EXISTS req.program_requirements_current (
  program_id UUID PRIMARY KEY REFERENCES core.programs(id) ON DELETE CASCADE,
  gre_requirement_type TEXT NOT NULL CHECK (gre_requirement_type IN ('required', 'not_required', 'conditional', 'unknown')),
  gre_description_raw TEXT NULL,
  gpa_min NUMERIC(3,2) NULL CHECK (gpa_min IS NULL OR (gpa_min >= 0 AND gpa_min <= 4.0)),
  gpa_raw TEXT NULL,
  english_requirement_status TEXT NULL CHECK (
    english_requirement_status IS NULL
    OR english_requirement_status IN ('required', 'not_required', 'conditional', 'unknown')
  ),
  english_score_raw TEXT NULL,
  pre_req_status TEXT NULL,
  icu_years_min NUMERIC(4,2) NULL CHECK (icu_years_min IS NULL OR (icu_years_min >= 0 AND icu_years_min <= 20)),
  icu_note_raw TEXT NULL,
  notes_raw TEXT NULL,
  bls_status TEXT NULL CHECK (bls_status IS NULL OR bls_status IN ('required', 'recommended', 'not_required', 'unknown')),
  acls_status TEXT NULL CHECK (acls_status IS NULL OR acls_status IN ('required', 'recommended', 'not_required', 'unknown')),
  pals_status TEXT NULL CHECK (pals_status IS NULL OR pals_status IN ('required', 'recommended', 'not_required', 'unknown')),
  ccrn_status TEXT NULL CHECK (ccrn_status IS NULL OR ccrn_status IN ('required', 'recommended', 'not_required', 'unknown')),
  shadowing_status TEXT NULL CHECK (shadowing_status IS NULL OR shadowing_status IN ('required', 'recommended', 'not_required', 'unknown')),
  recommendation_count SMALLINT NULL CHECK (recommendation_count IS NULL OR (recommendation_count >= 0 AND recommendation_count <= 10)),
  recommendation_raw TEXT NULL,
  application_open_raw TEXT NULL,
  application_open_date DATE NULL,
  application_deadline_raw TEXT NULL,
  application_deadline_date DATE NULL,
  rolling_status TEXT NULL CHECK (rolling_status IS NULL OR rolling_status IN ('true', 'false', 'unknown')),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT ck_req_program_requirements_order CHECK (
    application_open_date IS NULL
    OR application_deadline_date IS NULL
    OR application_deadline_date >= application_open_date
  )
);

INSERT INTO req.program_requirements_current (
  program_id,
  gre_requirement_type,
  gre_description_raw,
  gpa_min,
  gpa_raw,
  english_requirement_status,
  english_score_raw,
  pre_req_status,
  icu_years_min,
  icu_note_raw,
  notes_raw,
  bls_status,
  acls_status,
  pals_status,
  ccrn_status,
  shadowing_status,
  recommendation_count,
  recommendation_raw,
  application_open_raw,
  application_open_date,
  application_deadline_raw,
  application_deadline_date,
  rolling_status
)
SELECT
  p.id AS program_id,
  COALESCE(ar.gre_requirement_type, 'unknown') AS gre_requirement_type,
  ar.gre_description_raw,
  ar.gpa_min,
  ar.gpa_raw,
  ar.english_requirement_status,
  ar.english_score_raw,
  ar.pre_req_status,
  ar.icu_years_min,
  ar.icu_note_raw,
  ar.notes_raw,
  cr.bls_status,
  cr.acls_status,
  cr.pals_status,
  cr.ccrn_status,
  cr.shadowing_status,
  cr.recommendation_count,
  cr.recommendation_raw,
  d.application_open_raw,
  d.application_open_date,
  d.application_deadline_raw,
  d.application_deadline_date,
  d.rolling_status
FROM core.programs p
LEFT JOIN req.admission_requirements ar ON ar.program_id = p.id
LEFT JOIN req.cert_requirements cr ON cr.program_id = p.id
LEFT JOIN LATERAL (
  SELECT d1.*
  FROM req.deadlines d1
  WHERE d1.program_id = p.id
  ORDER BY d1.updated_at DESC
  LIMIT 1
) d ON TRUE
ON CONFLICT (program_id)
DO UPDATE SET
  gre_requirement_type = EXCLUDED.gre_requirement_type,
  gre_description_raw = EXCLUDED.gre_description_raw,
  gpa_min = EXCLUDED.gpa_min,
  gpa_raw = EXCLUDED.gpa_raw,
  english_requirement_status = EXCLUDED.english_requirement_status,
  english_score_raw = EXCLUDED.english_score_raw,
  pre_req_status = EXCLUDED.pre_req_status,
  icu_years_min = EXCLUDED.icu_years_min,
  icu_note_raw = EXCLUDED.icu_note_raw,
  notes_raw = EXCLUDED.notes_raw,
  bls_status = EXCLUDED.bls_status,
  acls_status = EXCLUDED.acls_status,
  pals_status = EXCLUDED.pals_status,
  ccrn_status = EXCLUDED.ccrn_status,
  shadowing_status = EXCLUDED.shadowing_status,
  recommendation_count = EXCLUDED.recommendation_count,
  recommendation_raw = EXCLUDED.recommendation_raw,
  application_open_raw = EXCLUDED.application_open_raw,
  application_open_date = EXCLUDED.application_open_date,
  application_deadline_raw = EXCLUDED.application_deadline_raw,
  application_deadline_date = EXCLUDED.application_deadline_date,
  rolling_status = EXCLUDED.rolling_status;

CREATE INDEX IF NOT EXISTS idx_req_program_requirements_deadline_date
ON req.program_requirements_current (application_deadline_date);

DROP TRIGGER IF EXISTS trg_set_updated_at_req_program_requirements_current ON req.program_requirements_current;
CREATE TRIGGER trg_set_updated_at_req_program_requirements_current
BEFORE UPDATE ON req.program_requirements_current
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

-- 2) Remove legacy view dependencies before dropping ing tables
DROP VIEW IF EXISTS ing.v_recent_changes_30d;
DROP VIEW IF EXISTS ops.v_program_quality;

-- 3) Drop obsolete tables
DROP TRIGGER IF EXISTS trg_set_updated_at_req_admission_requirements ON req.admission_requirements;
DROP TRIGGER IF EXISTS trg_set_updated_at_req_cert_requirements ON req.cert_requirements;
DROP TRIGGER IF EXISTS trg_set_updated_at_req_deadlines ON req.deadlines;
DROP TABLE IF EXISTS req.admission_requirements;
DROP TABLE IF EXISTS req.cert_requirements;
DROP TABLE IF EXISTS req.deadlines;

DROP TABLE IF EXISTS ing.change_events;
DROP TABLE IF EXISTS ing.snapshots;
DROP TABLE IF EXISTS ing.sources;

DROP TABLE IF EXISTS ops.etl_run_errors;
DROP TABLE IF EXISTS ops.enum_codes;

-- 4) Remove CSV legacy rows from core.programs and orphan schools
DELETE FROM core.programs
WHERE school_search_id IS NULL
  AND status_source IS NULL;

DELETE FROM core.schools s
WHERE NOT EXISTS (
  SELECT 1
  FROM core.programs p
  WHERE p.school_id = s.id
);

COMMIT;
