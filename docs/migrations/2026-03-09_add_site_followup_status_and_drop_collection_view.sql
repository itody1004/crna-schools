DROP VIEW IF EXISTS public.site_data_collection_status_view;

ALTER TABLE public.site_data_programs
  ADD COLUMN IF NOT EXISTS site_followup_status TEXT NOT NULL DEFAULT 'ready';

DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1
    FROM pg_constraint
    WHERE conname = 'site_data_programs_site_followup_status_check'
  ) THEN
    ALTER TABLE public.site_data_programs
      ADD CONSTRAINT site_data_programs_site_followup_status_check
      CHECK (site_followup_status IN ('ready', 'needs_browser', 'parse_failed', 'json_only', 'needs_followup'));
  END IF;
END $$;
