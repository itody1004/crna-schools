BEGIN;

CREATE TABLE IF NOT EXISTS public.match_review_queue (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  source_system TEXT NOT NULL CHECK (source_system IN ('school_search', 'coa')),
  source_record_id UUID NOT NULL,
  source_name_raw TEXT NOT NULL,
  source_name_norm TEXT NOT NULL,
  state_code TEXT NOT NULL DEFAULT '',
  candidate_program_ids JSONB NOT NULL DEFAULT '[]'::jsonb,
  candidate_scores JSONB NOT NULL DEFAULT '{}'::jsonb,
  status TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'resolved', 'rejected')),
  resolution_program_id UUID NULL REFERENCES public.school_programs(id) ON DELETE SET NULL,
  note TEXT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  resolved_at TIMESTAMPTZ NULL,
  CONSTRAINT uq_match_review_queue_source_record UNIQUE (source_system, source_record_id)
);

CREATE INDEX IF NOT EXISTS idx_match_review_queue_status
ON public.match_review_queue (status);

DO $$
BEGIN
  IF EXISTS (
    SELECT 1
    FROM information_schema.tables
    WHERE table_schema = 'ops' AND table_name = 'match_review_queue'
  ) THEN
    INSERT INTO public.match_review_queue (
      id,
      source_system,
      source_record_id,
      source_name_raw,
      source_name_norm,
      state_code,
      candidate_program_ids,
      candidate_scores,
      status,
      resolution_program_id,
      note,
      created_at,
      updated_at,
      resolved_at
    )
    SELECT
      id,
      source_system,
      source_record_id,
      source_name_raw,
      source_name_norm,
      state_code,
      candidate_program_ids,
      candidate_scores,
      status,
      resolution_program_id,
      note,
      created_at,
      updated_at,
      resolved_at
    FROM ops.match_review_queue
    ON CONFLICT (source_system, source_record_id)
    DO UPDATE SET
      source_name_raw = EXCLUDED.source_name_raw,
      source_name_norm = EXCLUDED.source_name_norm,
      state_code = EXCLUDED.state_code,
      candidate_program_ids = EXCLUDED.candidate_program_ids,
      candidate_scores = EXCLUDED.candidate_scores,
      status = EXCLUDED.status,
      resolution_program_id = EXCLUDED.resolution_program_id,
      note = EXCLUDED.note,
      updated_at = EXCLUDED.updated_at,
      resolved_at = EXCLUDED.resolved_at;
  END IF;
END
$$;

DROP TRIGGER IF EXISTS trg_set_updated_at_ops_match_review_queue ON ops.match_review_queue;
DROP TABLE IF EXISTS ops.dq_issues CASCADE;
DROP TABLE IF EXISTS ops.match_review_queue CASCADE;
DROP TABLE IF EXISTS ops.etl_runs CASCADE;
DROP SCHEMA IF EXISTS ops;

DROP TRIGGER IF EXISTS trg_set_updated_at_match_review_queue ON public.match_review_queue;
CREATE TRIGGER trg_set_updated_at_match_review_queue
BEFORE UPDATE ON public.match_review_queue
FOR EACH ROW
EXECUTE FUNCTION public.set_updated_at();

COMMIT;
