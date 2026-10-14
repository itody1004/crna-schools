ALTER TABLE public.site_data_programs
ADD COLUMN IF NOT EXISTS program_name TEXT;

UPDATE public.site_data_programs sdp
SET program_name = sp.school_name
FROM public.school_programs sp
WHERE sp.id = sdp.program_id
  AND (sdp.program_name IS NULL OR sdp.program_name IS DISTINCT FROM sp.school_name);

CREATE OR REPLACE FUNCTION public.set_site_data_program_name()
RETURNS trigger
LANGUAGE plpgsql
AS $$
BEGIN
  SELECT sp.school_name
  INTO NEW.program_name
  FROM public.school_programs sp
  WHERE sp.id = NEW.program_id;

  IF NEW.program_name IS NULL THEN
    RAISE EXCEPTION 'Missing school_programs row for program_id %', NEW.program_id;
  END IF;

  RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_set_site_data_program_name
ON public.site_data_programs;

CREATE TRIGGER trg_set_site_data_program_name
BEFORE INSERT OR UPDATE
ON public.site_data_programs
FOR EACH ROW
EXECUTE FUNCTION public.set_site_data_program_name();

CREATE OR REPLACE FUNCTION public.sync_site_data_program_name_from_school_programs()
RETURNS trigger
LANGUAGE plpgsql
AS $$
BEGIN
  UPDATE public.site_data_programs
  SET program_name = NEW.school_name
  WHERE program_id = NEW.id;

  RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_sync_site_data_program_name_from_school_programs
ON public.school_programs;

CREATE TRIGGER trg_sync_site_data_program_name_from_school_programs
AFTER UPDATE OF school_name
ON public.school_programs
FOR EACH ROW
EXECUTE FUNCTION public.sync_site_data_program_name_from_school_programs();

ALTER TABLE public.site_data_programs
ALTER COLUMN program_name SET NOT NULL;
