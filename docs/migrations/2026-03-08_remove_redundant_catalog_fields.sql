BEGIN;

DELETE FROM public.program_aliases
WHERE source_system = 'canonical';

ALTER TABLE public.school_programs
  DROP COLUMN IF EXISTS school_id,
  DROP COLUMN IF EXISTS rank_tier,
  DROP COLUMN IF EXISTS program_slug;

ALTER TABLE public.program_aliases
  DROP COLUMN IF EXISTS active;

ALTER TABLE public.program_aliases
  DROP CONSTRAINT IF EXISTS program_aliases_source_system_check;

ALTER TABLE public.program_aliases
  ADD CONSTRAINT program_aliases_source_system_check
  CHECK (source_system IN ('school_search', 'coa', 'manual', 'site_data'));

COMMIT;
