BEGIN;

CREATE TABLE IF NOT EXISTS ops.program_name_aliases (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  source TEXT NOT NULL,
  alias_raw TEXT NOT NULL,
  alias_norm TEXT NOT NULL,
  state_code TEXT NOT NULL DEFAULT '',
  program_id UUID NOT NULL REFERENCES core.programs(id) ON DELETE CASCADE,
  match_method TEXT NOT NULL CHECK (match_method IN ('manual', 'auto_exact', 'auto_fuzzy')),
  confidence NUMERIC(4,3) NOT NULL DEFAULT 1.000 CHECK (confidence >= 0 AND confidence <= 1),
  manual_locked BOOLEAN NOT NULL DEFAULT FALSE,
  active BOOLEAN NOT NULL DEFAULT TRUE,
  note TEXT NULL,
  first_seen_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  last_seen_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_ops_program_name_aliases_source_norm_state UNIQUE (source, alias_norm, state_code)
);

CREATE INDEX IF NOT EXISTS idx_ops_program_name_aliases_program_id
ON ops.program_name_aliases (program_id);

CREATE TABLE IF NOT EXISTS ops.match_review_queue (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  etl_run_id UUID NOT NULL REFERENCES ops.etl_runs(id) ON DELETE CASCADE,
  source TEXT NOT NULL,
  coa_program_name TEXT NOT NULL,
  coa_program_name_norm TEXT NOT NULL,
  state_code TEXT NOT NULL DEFAULT '',
  candidate_program_ids JSONB NOT NULL DEFAULT '[]'::jsonb,
  candidate_scores JSONB NOT NULL DEFAULT '{}'::jsonb,
  status TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'resolved', 'rejected')),
  resolution_program_id UUID NULL REFERENCES core.programs(id) ON DELETE SET NULL,
  note TEXT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  resolved_at TIMESTAMPTZ NULL,
  CONSTRAINT uq_ops_match_review_queue_source_norm_state UNIQUE (source, coa_program_name_norm, state_code)
);

CREATE INDEX IF NOT EXISTS idx_ops_match_review_queue_status
ON ops.match_review_queue (status);

CREATE INDEX IF NOT EXISTS idx_ops_match_review_queue_etl_run_id
ON ops.match_review_queue (etl_run_id);

DROP TRIGGER IF EXISTS trg_set_updated_at_ops_program_name_aliases ON ops.program_name_aliases;
CREATE TRIGGER trg_set_updated_at_ops_program_name_aliases
BEFORE UPDATE ON ops.program_name_aliases
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

DROP TRIGGER IF EXISTS trg_set_updated_at_ops_match_review_queue ON ops.match_review_queue;
CREATE TRIGGER trg_set_updated_at_ops_match_review_queue
BEFORE UPDATE ON ops.match_review_queue
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

COMMIT;
