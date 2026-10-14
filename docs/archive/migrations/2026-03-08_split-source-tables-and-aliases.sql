BEGIN;

CREATE TABLE IF NOT EXISTS public.school_search_current (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  program_id UUID NOT NULL UNIQUE REFERENCES public.school_programs(id) ON DELETE CASCADE,
  school_search_id TEXT NOT NULL UNIQUE,
  program_name_raw TEXT NOT NULL,
  program_name_norm TEXT NOT NULL,
  state_code TEXT NOT NULL DEFAULT '',
  city_raw TEXT NOT NULL DEFAULT '',
  detail_url TEXT NOT NULL,
  source_url TEXT NOT NULL,
  payload_json JSONB NOT NULL,
  payload_hash TEXT NOT NULL,
  fetched_at TIMESTAMPTZ NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_school_search_current_norm_state
ON public.school_search_current (program_name_norm, state_code);

CREATE TABLE IF NOT EXISTS public.school_search_snapshots (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  school_search_current_id UUID NOT NULL REFERENCES public.school_search_current(id) ON DELETE CASCADE,
  payload_json JSONB NOT NULL,
  payload_hash TEXT NOT NULL,
  fetched_at TIMESTAMPTZ NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_school_search_snapshots_hash UNIQUE (school_search_current_id, payload_hash)
);

CREATE INDEX IF NOT EXISTS idx_school_search_snapshots_current_id
ON public.school_search_snapshots (school_search_current_id);

CREATE TABLE IF NOT EXISTS public.coa_current (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  program_id UUID NULL REFERENCES public.school_programs(id) ON DELETE SET NULL,
  coa_program_name_raw TEXT NOT NULL,
  coa_program_name_norm TEXT NOT NULL UNIQUE,
  state_code TEXT NOT NULL DEFAULT '',
  city_raw TEXT NOT NULL DEFAULT '',
  source_url TEXT NOT NULL,
  decision_pdf_url TEXT NULL,
  payload_json JSONB NOT NULL,
  payload_hash TEXT NOT NULL,
  match_method TEXT NULL CHECK (match_method IS NULL OR match_method IN ('bootstrap', 'auto_exact', 'auto_fuzzy', 'manual')),
  confidence NUMERIC(4,3) NULL CHECK (confidence IS NULL OR (confidence >= 0 AND confidence <= 1)),
  manual_locked BOOLEAN NOT NULL DEFAULT FALSE,
  note TEXT NULL,
  fetched_at TIMESTAMPTZ NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_coa_current_norm_state
ON public.coa_current (coa_program_name_norm, state_code);

CREATE UNIQUE INDEX IF NOT EXISTS uq_coa_current_program_id
ON public.coa_current (program_id)
WHERE program_id IS NOT NULL;

CREATE TABLE IF NOT EXISTS public.coa_snapshots (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  coa_current_id UUID NOT NULL REFERENCES public.coa_current(id) ON DELETE CASCADE,
  payload_json JSONB NOT NULL,
  payload_hash TEXT NOT NULL,
  fetched_at TIMESTAMPTZ NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_coa_snapshots_hash UNIQUE (coa_current_id, payload_hash)
);

CREATE INDEX IF NOT EXISTS idx_coa_snapshots_current_id
ON public.coa_snapshots (coa_current_id);

CREATE TABLE IF NOT EXISTS public.program_aliases (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  program_id UUID NOT NULL REFERENCES public.school_programs(id) ON DELETE CASCADE,
  source_system TEXT NOT NULL CHECK (source_system IN ('canonical', 'school_search', 'coa', 'manual', 'school_site')),
  alias_raw TEXT NOT NULL,
  alias_norm TEXT NOT NULL,
  state_code TEXT NOT NULL DEFAULT '',
  alias_type TEXT NOT NULL CHECK (alias_type IN ('official', 'historical', 'manual', 'brand_rename')),
  active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_program_aliases_program_source_norm UNIQUE (program_id, source_system, alias_norm, state_code)
);

CREATE INDEX IF NOT EXISTS idx_program_aliases_norm_state
ON public.program_aliases (alias_norm, state_code);

CREATE INDEX IF NOT EXISTS idx_program_aliases_program_id
ON public.program_aliases (program_id);

INSERT INTO public.school_search_current (
  id,
  program_id,
  school_search_id,
  program_name_raw,
  program_name_norm,
  state_code,
  city_raw,
  detail_url,
  source_url,
  payload_json,
  payload_hash,
  fetched_at,
  created_at,
  updated_at
)
SELECT
  src.id,
  sl.program_id,
  src.source_key,
  src.source_name_raw,
  src.source_name_norm,
  src.state_code,
  src.city_raw,
  COALESCE(src.detail_url, src.payload_json #>> '{result_card,detail_action_rel}', ''),
  src.source_url,
  src.payload_json,
  src.payload_hash,
  src.fetched_at,
  src.created_at,
  src.updated_at
FROM public.source_records_current src
JOIN public.source_links sl
  ON sl.source_record_id = src.id
 AND sl.source_system = 'school_search'
 AND sl.active = TRUE
WHERE src.source_system = 'school_search'
ON CONFLICT (id) DO UPDATE SET
  program_id = EXCLUDED.program_id,
  school_search_id = EXCLUDED.school_search_id,
  program_name_raw = EXCLUDED.program_name_raw,
  program_name_norm = EXCLUDED.program_name_norm,
  state_code = EXCLUDED.state_code,
  city_raw = EXCLUDED.city_raw,
  detail_url = EXCLUDED.detail_url,
  source_url = EXCLUDED.source_url,
  payload_json = EXCLUDED.payload_json,
  payload_hash = EXCLUDED.payload_hash,
  fetched_at = EXCLUDED.fetched_at,
  created_at = EXCLUDED.created_at,
  updated_at = EXCLUDED.updated_at;

INSERT INTO public.school_search_snapshots (
  id,
  school_search_current_id,
  payload_json,
  payload_hash,
  fetched_at,
  created_at
)
SELECT
  snap.id,
  snap.source_record_id,
  snap.payload_json,
  snap.payload_hash,
  snap.fetched_at,
  snap.created_at
FROM public.source_record_snapshots snap
JOIN public.source_records_current src
  ON src.id = snap.source_record_id
WHERE src.source_system = 'school_search'
ON CONFLICT (id) DO UPDATE SET
  school_search_current_id = EXCLUDED.school_search_current_id,
  payload_json = EXCLUDED.payload_json,
  payload_hash = EXCLUDED.payload_hash,
  fetched_at = EXCLUDED.fetched_at,
  created_at = EXCLUDED.created_at;

INSERT INTO public.coa_current (
  id,
  program_id,
  coa_program_name_raw,
  coa_program_name_norm,
  state_code,
  city_raw,
  source_url,
  decision_pdf_url,
  payload_json,
  payload_hash,
  match_method,
  confidence,
  manual_locked,
  note,
  fetched_at,
  created_at,
  updated_at
)
SELECT
  src.id,
  sl.program_id,
  src.source_name_raw,
  src.source_name_norm,
  src.state_code,
  src.city_raw,
  src.source_url,
  src.decision_pdf_url,
  src.payload_json,
  src.payload_hash,
  sl.match_method,
  sl.confidence,
  COALESCE(sl.manual_locked, FALSE),
  sl.note,
  src.fetched_at,
  src.created_at,
  src.updated_at
FROM public.source_records_current src
LEFT JOIN public.source_links sl
  ON sl.source_record_id = src.id
 AND sl.source_system = 'coa'
 AND sl.active = TRUE
WHERE src.source_system = 'coa'
ON CONFLICT (id) DO UPDATE SET
  program_id = EXCLUDED.program_id,
  coa_program_name_raw = EXCLUDED.coa_program_name_raw,
  coa_program_name_norm = EXCLUDED.coa_program_name_norm,
  state_code = EXCLUDED.state_code,
  city_raw = EXCLUDED.city_raw,
  source_url = EXCLUDED.source_url,
  decision_pdf_url = EXCLUDED.decision_pdf_url,
  payload_json = EXCLUDED.payload_json,
  payload_hash = EXCLUDED.payload_hash,
  match_method = EXCLUDED.match_method,
  confidence = EXCLUDED.confidence,
  manual_locked = EXCLUDED.manual_locked,
  note = EXCLUDED.note,
  fetched_at = EXCLUDED.fetched_at,
  created_at = EXCLUDED.created_at,
  updated_at = EXCLUDED.updated_at;

INSERT INTO public.coa_snapshots (
  id,
  coa_current_id,
  payload_json,
  payload_hash,
  fetched_at,
  created_at
)
SELECT
  snap.id,
  snap.source_record_id,
  snap.payload_json,
  snap.payload_hash,
  snap.fetched_at,
  snap.created_at
FROM public.source_record_snapshots snap
JOIN public.source_records_current src
  ON src.id = snap.source_record_id
WHERE src.source_system = 'coa'
ON CONFLICT (id) DO UPDATE SET
  coa_current_id = EXCLUDED.coa_current_id,
  payload_json = EXCLUDED.payload_json,
  payload_hash = EXCLUDED.payload_hash,
  fetched_at = EXCLUDED.fetched_at,
  created_at = EXCLUDED.created_at;

INSERT INTO public.program_aliases (
  program_id,
  source_system,
  alias_raw,
  alias_norm,
  state_code,
  alias_type,
  active,
  created_at,
  updated_at
)
SELECT
  sp.id,
  'canonical',
  sp.display_name,
  COALESCE(ss.program_name_norm, regexp_replace(lower(sp.display_name), '[^a-z0-9]+', '', 'g')),
  sp.state,
  'official',
  TRUE,
  NOW(),
  NOW()
FROM public.school_programs sp
LEFT JOIN public.school_search_current ss
  ON ss.program_id = sp.id
ON CONFLICT (program_id, source_system, alias_norm, state_code) DO NOTHING;

INSERT INTO public.program_aliases (
  program_id,
  source_system,
  alias_raw,
  alias_norm,
  state_code,
  alias_type,
  active,
  created_at,
  updated_at
)
SELECT
  program_id,
  'school_search',
  program_name_raw,
  program_name_norm,
  state_code,
  'official',
  TRUE,
  created_at,
  updated_at
FROM public.school_search_current
ON CONFLICT (program_id, source_system, alias_norm, state_code) DO NOTHING;

INSERT INTO public.program_aliases (
  program_id,
  source_system,
  alias_raw,
  alias_norm,
  state_code,
  alias_type,
  active,
  created_at,
  updated_at
)
SELECT
  program_id,
  'coa',
  coa_program_name_raw,
  coa_program_name_norm,
  state_code,
  CASE WHEN manual_locked OR match_method = 'manual' THEN 'manual' ELSE 'official' END,
  TRUE,
  created_at,
  updated_at
FROM public.coa_current
WHERE program_id IS NOT NULL
ON CONFLICT (program_id, source_system, alias_norm, state_code) DO NOTHING;

DROP TRIGGER IF EXISTS trg_set_updated_at_source_records_current ON public.source_records_current;
DROP TRIGGER IF EXISTS trg_set_updated_at_source_links ON public.source_links;

DROP TABLE IF EXISTS public.source_record_snapshots CASCADE;
DROP TABLE IF EXISTS public.source_links CASCADE;
DROP TABLE IF EXISTS public.source_records_current CASCADE;

DROP TRIGGER IF EXISTS trg_set_updated_at_school_search_current ON public.school_search_current;
CREATE TRIGGER trg_set_updated_at_school_search_current
BEFORE UPDATE ON public.school_search_current
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_set_updated_at_coa_current ON public.coa_current;
CREATE TRIGGER trg_set_updated_at_coa_current
BEFORE UPDATE ON public.coa_current
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_set_updated_at_program_aliases ON public.program_aliases;
CREATE TRIGGER trg_set_updated_at_program_aliases
BEFORE UPDATE ON public.program_aliases
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

COMMIT;
