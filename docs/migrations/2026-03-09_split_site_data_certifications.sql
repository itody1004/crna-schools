BEGIN;

CREATE TABLE IF NOT EXISTS public.site_detail_certifications (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  program_id UUID NOT NULL REFERENCES public.school_programs(id) ON DELETE CASCADE,
  page_current_id UUID NULL REFERENCES public.site_data_pages_current(id) ON DELETE SET NULL,
  cert_key TEXT NOT NULL CHECK (
    cert_key IN ('bls', 'acls', 'pals', 'ccrn', 'other')
  ),
  requirement_level TEXT NOT NULL DEFAULT 'unknown' CHECK (
    requirement_level IN ('required', 'preferred', 'conditional', 'unknown')
  ),
  stage_raw TEXT NULL,
  required_bool BOOLEAN NULL,
  note TEXT NULL,
  evidence_snippet TEXT NULL,
  source_url TEXT NOT NULL,
  verified_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_site_detail_certifications_program_cert_source
    UNIQUE NULLS NOT DISTINCT (program_id, cert_key, stage_raw, source_url)
);

CREATE INDEX IF NOT EXISTS idx_site_detail_certifications_program_id
ON public.site_detail_certifications (program_id);

CREATE INDEX IF NOT EXISTS idx_site_detail_certifications_cert_key
ON public.site_detail_certifications (cert_key);

WITH certification_lines AS (
  SELECT
    sdp.program_id,
    trim(line) AS line
  FROM public.site_data_programs sdp,
       LATERAL regexp_split_to_table(COALESCE(sdp.certification_note, ''), E'\\n+') AS line
  WHERE COALESCE(trim(line), '') <> ''
),
parsed AS (
  SELECT
    cl.program_id,
    lower(trim(split_part(cl.line, '|', 1))) AS cert_key,
    lower(trim(split_part(cl.line, '|', 2))) AS requirement_level,
    nullif(trim(split_part(cl.line, '|', 3)), '') AS stage_raw,
    nullif(trim(split_part(cl.line, '|', 4)), '') AS note,
    nullif(trim(split_part(cl.line, '|', 5)), '') AS source_url
  FROM certification_lines cl
),
page_match AS (
  SELECT
    p.program_id,
    p.cert_key,
    p.requirement_level,
    p.stage_raw,
    p.note,
    p.source_url,
    c.id AS page_current_id
  FROM parsed p
  LEFT JOIN public.site_data_pages_current c
    ON c.program_id = p.program_id
   AND c.page_url = p.source_url
)
INSERT INTO public.site_detail_certifications (
  program_id,
  page_current_id,
  cert_key,
  requirement_level,
  stage_raw,
  required_bool,
  note,
  evidence_snippet,
  source_url,
  verified_at
)
SELECT
  program_id,
  page_current_id,
  CASE
    WHEN cert_key IN ('bls', 'acls', 'pals', 'ccrn') THEN cert_key
    ELSE 'other'
  END,
  CASE
    WHEN requirement_level IN ('required', 'preferred', 'conditional', 'unknown') THEN requirement_level
    ELSE 'unknown'
  END,
  stage_raw,
  CASE
    WHEN requirement_level = 'required' THEN TRUE
    WHEN requirement_level IN ('preferred', 'conditional') THEN FALSE
    ELSE NULL
  END,
  note,
  note,
  source_url,
  NOW()
FROM page_match
WHERE source_url IS NOT NULL
ON CONFLICT (program_id, cert_key, stage_raw, source_url)
DO UPDATE SET
  page_current_id = EXCLUDED.page_current_id,
  requirement_level = EXCLUDED.requirement_level,
  required_bool = EXCLUDED.required_bool,
  note = EXCLUDED.note,
  evidence_snippet = EXCLUDED.evidence_snippet,
  verified_at = EXCLUDED.verified_at;

ALTER TABLE public.site_data_programs
  DROP COLUMN IF EXISTS bls_required,
  DROP COLUMN IF EXISTS acls_required,
  DROP COLUMN IF EXISTS pals_required,
  DROP COLUMN IF EXISTS ccrn_required,
  DROP COLUMN IF EXISTS certification_note;

DROP TRIGGER IF EXISTS trg_set_updated_at_site_detail_certifications ON public.site_detail_certifications;
CREATE TRIGGER trg_set_updated_at_site_detail_certifications
BEFORE UPDATE ON public.site_detail_certifications
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

COMMIT;
