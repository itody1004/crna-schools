BEGIN;

DROP INDEX IF EXISTS public.idx_program_aliases_norm_state;

ALTER TABLE public.program_aliases
  DROP CONSTRAINT IF EXISTS uq_program_aliases_program_source_norm;

ALTER TABLE public.program_aliases
  DROP COLUMN IF EXISTS state_code;

ALTER TABLE public.program_aliases
  ADD CONSTRAINT uq_program_aliases_program_source_norm
  UNIQUE (program_id, source_system, alias_norm);

CREATE INDEX IF NOT EXISTS idx_program_aliases_norm
ON public.program_aliases (alias_norm);

COMMIT;
