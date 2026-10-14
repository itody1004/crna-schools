BEGIN;

CREATE TABLE IF NOT EXISTS public.site_data_crawl_profiles (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  program_id UUID NOT NULL UNIQUE REFERENCES public.school_programs(id) ON DELETE CASCADE,
  preferred_fetch_method TEXT NOT NULL DEFAULT 'http_simple' CHECK (
    preferred_fetch_method IN ('http_simple', 'http_headers', 'browser', 'manual')
  ),
  preferred_discovery_method TEXT NOT NULL DEFAULT 'seed_only' CHECK (
    preferred_discovery_method IN ('seed_only', 'seed_plus_search_manual', 'search_manual_only', 'manual_only')
  ),
  profile_status TEXT NOT NULL DEFAULT 'active' CHECK (
    profile_status IN ('active', 'needs_browser', 'blocked', 'manual_review')
  ),
  last_successful_fetch_method TEXT NULL CHECK (
    last_successful_fetch_method IS NULL OR last_successful_fetch_method IN ('http_simple', 'http_headers', 'browser', 'manual')
  ),
  last_http_status INTEGER NULL,
  search_query_hint TEXT NULL,
  notes TEXT NULL,
  last_attempted_at TIMESTAMPTZ NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_site_data_crawl_profiles_status
ON public.site_data_crawl_profiles (profile_status);

INSERT INTO public.site_data_crawl_profiles (
  program_id,
  preferred_fetch_method,
  preferred_discovery_method,
  profile_status,
  last_successful_fetch_method,
  last_http_status,
  notes,
  last_attempted_at
)
SELECT
  sp.id,
  CASE
    WHEN EXISTS (
      SELECT 1
      FROM public.site_data_pages_current p
      WHERE p.program_id = sp.id
        AND p.fetch_status = 'ignored'
        AND p.http_status = 403
    ) THEN 'browser'
    ELSE 'http_simple'
  END,
  CASE
    WHEN EXISTS (
      SELECT 1
      FROM public.site_data_pages_current p
      WHERE p.program_id = sp.id
        AND p.discovery_method = 'search_manual'
    ) THEN 'seed_plus_search_manual'
    ELSE 'seed_only'
  END,
  CASE
    WHEN EXISTS (
      SELECT 1
      FROM public.site_data_pages_current p
      WHERE p.program_id = sp.id
        AND p.fetch_status = 'ignored'
        AND p.http_status = 403
    ) THEN 'needs_browser'
    ELSE 'active'
  END,
  CASE
    WHEN EXISTS (
      SELECT 1
      FROM public.site_data_pages_current p
      WHERE p.program_id = sp.id
        AND p.fetch_status = 'fetched'
    ) THEN 'http_simple'
    ELSE NULL
  END,
  (
    SELECT p.http_status
    FROM public.site_data_pages_current p
    WHERE p.program_id = sp.id
    ORDER BY COALESCE(p.fetched_at, p.updated_at, p.created_at) DESC NULLS LAST, p.id DESC
    LIMIT 1
  ) AS last_http_status,
  CASE
    WHEN EXISTS (
      SELECT 1
      FROM public.site_data_pages_current p
      WHERE p.program_id = sp.id
        AND p.fetch_status = 'ignored'
        AND p.http_status = 403
    ) THEN 'Simple fetch blocked; browser fallback likely required.'
    ELSE NULL
  END,
  (
    SELECT MAX(COALESCE(p.fetched_at, p.updated_at, p.created_at))
    FROM public.site_data_pages_current p
    WHERE p.program_id = sp.id
  ) AS last_attempted_at
FROM public.school_programs sp
ON CONFLICT (program_id) DO NOTHING;

CREATE TABLE IF NOT EXISTS public.site_data_english_requirements (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  program_id UUID NOT NULL REFERENCES public.school_programs(id) ON DELETE CASCADE,
  page_current_id UUID NULL REFERENCES public.site_data_pages_current(id) ON DELETE SET NULL,
  exam_key TEXT NOT NULL,
  requirement_level TEXT NOT NULL DEFAULT 'required' CHECK (
    requirement_level IN ('required', 'preferred', 'conditional', 'unknown')
  ),
  stage TEXT NOT NULL DEFAULT 'application' CHECK (
    stage IN ('application', 'admission', 'matriculation', 'program_start', 'ongoing', 'unknown')
  ),
  applies_to TEXT NULL,
  overall_min_score NUMERIC(8,2) NULL,
  speaking_min_score NUMERIC(8,2) NULL,
  writing_min_score NUMERIC(8,2) NULL,
  reading_min_score NUMERIC(8,2) NULL,
  listening_min_score NUMERIC(8,2) NULL,
  score_note TEXT NULL,
  waiver_note TEXT NULL,
  evidence_snippet TEXT NULL,
  source_url TEXT NOT NULL,
  verified_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_site_data_english_requirements_program_exam_source
    UNIQUE NULLS NOT DISTINCT (program_id, exam_key, applies_to, source_url)
);

CREATE INDEX IF NOT EXISTS idx_site_data_english_requirements_program_id
ON public.site_data_english_requirements (program_id);

CREATE INDEX IF NOT EXISTS idx_site_data_english_requirements_exam_key
ON public.site_data_english_requirements (exam_key);

ALTER TABLE public.site_data_cost_items
  ADD COLUMN IF NOT EXISTS applies_to TEXT NULL;

DROP TRIGGER IF EXISTS trg_set_updated_at_site_data_crawl_profiles ON public.site_data_crawl_profiles;
CREATE TRIGGER trg_set_updated_at_site_data_crawl_profiles
BEFORE UPDATE ON public.site_data_crawl_profiles
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_set_updated_at_site_data_english_requirements ON public.site_data_english_requirements;
CREATE TRIGGER trg_set_updated_at_site_data_english_requirements
BEFORE UPDATE ON public.site_data_english_requirements
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

COMMIT;
