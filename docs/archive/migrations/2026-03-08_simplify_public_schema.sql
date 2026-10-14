BEGIN;

INSERT INTO public.school_programs (
  id,
  school_id,
  state,
  location,
  school_name,
  slug,
  rank_tier,
  latitude,
  longitude,
  geo_source,
  geo_confidence,
  geo_query,
  geo_last_error,
  geo_updated_at,
  display_name,
  program_slug,
  crna_lifecycle_status,
  status_reason,
  created_at,
  updated_at
)
SELECT
  p.id,
  s.id,
  s.state,
  s.location,
  s.name,
  s.slug,
  s.rank_tier,
  s.latitude,
  s.longitude,
  s.geo_source,
  s.geo_confidence,
  s.geo_query,
  s.geo_last_error,
  s.geo_updated_at,
  p.display_name,
  p.program_slug,
  p.crna_lifecycle_status,
  p.status_reason,
  LEAST(s.created_at, p.created_at),
  GREATEST(s.updated_at, p.updated_at)
FROM core.programs p
JOIN core.schools s ON s.id = p.school_id
ON CONFLICT (id) DO UPDATE SET
  school_id = EXCLUDED.school_id,
  state = EXCLUDED.state,
  location = EXCLUDED.location,
  school_name = EXCLUDED.school_name,
  slug = EXCLUDED.slug,
  rank_tier = EXCLUDED.rank_tier,
  latitude = EXCLUDED.latitude,
  longitude = EXCLUDED.longitude,
  geo_source = EXCLUDED.geo_source,
  geo_confidence = EXCLUDED.geo_confidence,
  geo_query = EXCLUDED.geo_query,
  geo_last_error = EXCLUDED.geo_last_error,
  geo_updated_at = EXCLUDED.geo_updated_at,
  display_name = EXCLUDED.display_name,
  program_slug = EXCLUDED.program_slug,
  crna_lifecycle_status = EXCLUDED.crna_lifecycle_status,
  status_reason = EXCLUDED.status_reason,
  created_at = EXCLUDED.created_at,
  updated_at = EXCLUDED.updated_at;

INSERT INTO public.source_records_current (
  id,
  source_system,
  source_key,
  source_name_raw,
  source_name_norm,
  state_code,
  city_raw,
  detail_url,
  source_url,
  decision_pdf_url,
  payload_json,
  payload_hash,
  fetched_at,
  created_at,
  updated_at
)
SELECT
  ss.id,
  'school_search',
  ss.school_search_id,
  ss.program_name_raw,
  ss.program_name_norm,
  COALESCE(ss.state_code, ''),
  COALESCE(ss.city_raw, ''),
  ss.detail_url,
  ss.source_url,
  NULL,
  ss.payload_json,
  ss.payload_hash,
  ss.fetched_at,
  ss.created_at,
  ss.updated_at
FROM raw_school_search.programs_current ss
ON CONFLICT (source_system, source_key) DO NOTHING;

INSERT INTO public.source_records_current (
  id,
  source_system,
  source_key,
  source_name_raw,
  source_name_norm,
  state_code,
  city_raw,
  detail_url,
  source_url,
  decision_pdf_url,
  payload_json,
  payload_hash,
  fetched_at,
  created_at,
  updated_at
)
SELECT
  coa.id,
  'coa',
  coa.coa_program_name_norm,
  coa.coa_program_name_raw,
  coa.coa_program_name_norm,
  COALESCE(coa.state_code, ''),
  COALESCE(coa.city_raw, ''),
  NULL,
  coa.source_url,
  coa.decision_pdf_url,
  coa.payload_json,
  coa.payload_hash,
  coa.fetched_at,
  coa.created_at,
  coa.updated_at
FROM raw_coa.programs_current coa
ON CONFLICT (source_system, source_key) DO NOTHING;

INSERT INTO public.source_record_snapshots (
  id,
  source_record_id,
  payload_json,
  payload_hash,
  fetched_at,
  created_at
)
SELECT
  snap.id,
  snap.program_current_id,
  snap.payload_json,
  snap.payload_hash,
  snap.fetched_at,
  snap.created_at
FROM raw_school_search.program_snapshots snap
ON CONFLICT (id) DO NOTHING;

INSERT INTO public.source_record_snapshots (
  id,
  source_record_id,
  payload_json,
  payload_hash,
  fetched_at,
  created_at
)
SELECT
  snap.id,
  snap.program_current_id,
  snap.payload_json,
  snap.payload_hash,
  snap.fetched_at,
  snap.created_at
FROM raw_coa.program_snapshots snap
ON CONFLICT (id) DO NOTHING;

INSERT INTO public.source_links (
  id,
  source_system,
  program_id,
  source_record_id,
  match_method,
  confidence,
  manual_locked,
  active,
  note,
  created_at,
  updated_at
)
SELECT
  link.id,
  'school_search',
  link.program_id,
  link.school_search_program_id,
  link.match_method,
  link.confidence,
  link.manual_locked,
  link.active,
  link.note,
  link.created_at,
  link.updated_at
FROM ops.program_school_search_links link
ON CONFLICT (id) DO NOTHING;

INSERT INTO public.source_links (
  id,
  source_system,
  program_id,
  source_record_id,
  match_method,
  confidence,
  manual_locked,
  active,
  note,
  created_at,
  updated_at
)
SELECT
  link.id,
  'coa',
  link.program_id,
  link.coa_program_id,
  link.match_method,
  link.confidence,
  link.manual_locked,
  link.active,
  link.note,
  link.created_at,
  link.updated_at
FROM ops.program_coa_links link
ON CONFLICT (id) DO NOTHING;

DO $$
BEGIN
  IF EXISTS (
    SELECT 1
    FROM pg_constraint
    WHERE conname = 'fk_ops_dq_issues_program_id_school_programs'
  ) THEN
    ALTER TABLE ops.dq_issues
      DROP CONSTRAINT fk_ops_dq_issues_program_id_school_programs;
  END IF;

  IF EXISTS (
    SELECT 1
    FROM pg_constraint
    WHERE conrelid = 'ops.dq_issues'::regclass
      AND confrelid = 'core.programs'::regclass
      AND contype = 'f'
  ) THEN
    EXECUTE (
      SELECT format('ALTER TABLE ops.dq_issues DROP CONSTRAINT %I', conname)
      FROM pg_constraint
      WHERE conrelid = 'ops.dq_issues'::regclass
        AND confrelid = 'core.programs'::regclass
        AND contype = 'f'
      LIMIT 1
    );
  END IF;

  ALTER TABLE ops.dq_issues
    ADD CONSTRAINT fk_ops_dq_issues_program_id_school_programs
    FOREIGN KEY (program_id) REFERENCES public.school_programs(id) ON DELETE SET NULL;
END;
$$;

DO $$
BEGIN
  IF EXISTS (
    SELECT 1
    FROM pg_constraint
    WHERE conname = 'fk_ops_match_review_queue_resolution_program_id_school_programs'
  ) THEN
    ALTER TABLE ops.match_review_queue
      DROP CONSTRAINT fk_ops_match_review_queue_resolution_program_id_school_programs;
  END IF;

  IF EXISTS (
    SELECT 1
    FROM pg_constraint
    WHERE conrelid = 'ops.match_review_queue'::regclass
      AND confrelid = 'core.programs'::regclass
      AND contype = 'f'
  ) THEN
    EXECUTE (
      SELECT format('ALTER TABLE ops.match_review_queue DROP CONSTRAINT %I', conname)
      FROM pg_constraint
      WHERE conrelid = 'ops.match_review_queue'::regclass
        AND confrelid = 'core.programs'::regclass
        AND contype = 'f'
      LIMIT 1
    );
  END IF;

  ALTER TABLE ops.match_review_queue
    ADD CONSTRAINT fk_ops_match_review_queue_resolution_program_id_school_programs
    FOREIGN KEY (resolution_program_id) REFERENCES public.school_programs(id) ON DELETE SET NULL;
END;
$$;

DROP TABLE IF EXISTS ops.program_coa_links CASCADE;
DROP TABLE IF EXISTS ops.program_school_search_links CASCADE;
DROP TABLE IF EXISTS raw_coa.program_snapshots CASCADE;
DROP TABLE IF EXISTS raw_coa.programs_current CASCADE;
DROP TABLE IF EXISTS raw_school_search.program_snapshots CASCADE;
DROP TABLE IF EXISTS raw_school_search.programs_current CASCADE;
DROP TABLE IF EXISTS core.programs CASCADE;
DROP TABLE IF EXISTS core.schools CASCADE;

DROP SCHEMA IF EXISTS raw_coa CASCADE;
DROP SCHEMA IF EXISTS raw_school_search CASCADE;
DROP SCHEMA IF EXISTS core CASCADE;

COMMIT;
