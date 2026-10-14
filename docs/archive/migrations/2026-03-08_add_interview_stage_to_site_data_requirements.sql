ALTER TABLE public.site_data_requirement_items
  DROP CONSTRAINT IF EXISTS site_data_requirement_items_stage_check;

ALTER TABLE public.site_data_requirement_items
  ADD CONSTRAINT site_data_requirement_items_stage_check
  CHECK (
    stage IN ('application', 'interview', 'admission', 'matriculation', 'program_start', 'ongoing', 'unknown')
  );

ALTER TABLE public.site_data_english_requirements
  DROP CONSTRAINT IF EXISTS site_data_english_requirements_stage_check;

ALTER TABLE public.site_data_english_requirements
  ADD CONSTRAINT site_data_english_requirements_stage_check
  CHECK (
    stage IN ('application', 'interview', 'admission', 'matriculation', 'program_start', 'ongoing', 'unknown')
  );
