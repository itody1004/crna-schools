ALTER TABLE public.site_data_programs
  ADD COLUMN IF NOT EXISTS class_size_min_numeric SMALLINT NULL,
  ADD COLUMN IF NOT EXISTS class_size_max_numeric SMALLINT NULL,
  ADD COLUMN IF NOT EXISTS avg_cases_min_numeric NUMERIC(8,2) NULL,
  ADD COLUMN IF NOT EXISTS avg_cases_max_numeric NUMERIC(8,2) NULL,
  ADD COLUMN IF NOT EXISTS avg_cases_qualifier TEXT NULL CHECK (
    avg_cases_qualifier IS NULL OR avg_cases_qualifier IN ('exact', 'range', 'at_least', 'more_than', 'approximate')
  ),
  ADD COLUMN IF NOT EXISTS avg_clinical_hours_min_numeric NUMERIC(8,2) NULL,
  ADD COLUMN IF NOT EXISTS avg_clinical_hours_max_numeric NUMERIC(8,2) NULL,
  ADD COLUMN IF NOT EXISTS avg_clinical_hours_qualifier TEXT NULL CHECK (
    avg_clinical_hours_qualifier IS NULL OR avg_clinical_hours_qualifier IN ('exact', 'range', 'at_least', 'more_than', 'approximate')
  );

UPDATE public.site_data_programs
SET
  class_size_min_numeric = CASE
    WHEN class_size_text ~ '\d+\s*-\s*\d+' THEN ((regexp_match(class_size_text, '(\d+)\s*-\s*(\d+)'))[1])::SMALLINT
    WHEN class_size_numeric IS NOT NULL THEN class_size_numeric
    WHEN class_size_text ~ '\d+' THEN ((regexp_match(class_size_text, '(\d+)'))[1])::SMALLINT
    ELSE NULL
  END,
  class_size_max_numeric = CASE
    WHEN class_size_text ~ '\d+\s*-\s*\d+' THEN ((regexp_match(class_size_text, '(\d+)\s*-\s*(\d+)'))[2])::SMALLINT
    WHEN class_size_numeric IS NOT NULL THEN class_size_numeric
    WHEN class_size_text ~ '\d+' THEN ((regexp_match(class_size_text, '(\d+)'))[1])::SMALLINT
    ELSE NULL
  END,
  avg_cases_min_numeric = CASE
    WHEN avg_cases_text ~ '\d+\s*-\s*\d+' THEN ((regexp_match(replace(avg_cases_text, ',', ''), '(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)'))[1])::NUMERIC(8,2)
    WHEN avg_cases_text ~* 'more than|at least|minimum|approx' THEN ((regexp_match(replace(avg_cases_text, ',', ''), '(\d+(?:\.\d+)?)'))[1])::NUMERIC(8,2)
    WHEN avg_cases_text ~ '\d+' THEN ((regexp_match(replace(avg_cases_text, ',', ''), '(\d+(?:\.\d+)?)'))[1])::NUMERIC(8,2)
    ELSE avg_cases_numeric
  END,
  avg_cases_max_numeric = CASE
    WHEN avg_cases_text ~ '\d+\s*-\s*\d+' THEN ((regexp_match(replace(avg_cases_text, ',', ''), '(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)'))[2])::NUMERIC(8,2)
    WHEN avg_cases_text ~ '\d+' AND avg_cases_text !~* 'more than|at least|minimum|approx' THEN ((regexp_match(replace(avg_cases_text, ',', ''), '(\d+(?:\.\d+)?)'))[1])::NUMERIC(8,2)
    ELSE NULL
  END,
  avg_cases_qualifier = CASE
    WHEN avg_cases_text ~ '\d+\s*-\s*\d+' THEN 'range'
    WHEN avg_cases_text ~* 'more than' THEN 'more_than'
    WHEN avg_cases_text ~* 'at least|minimum' THEN 'at_least'
    WHEN avg_cases_text ~* 'about|approximately|approx' THEN 'approximate'
    WHEN avg_cases_text ~ '\d+' OR avg_cases_numeric IS NOT NULL THEN 'exact'
    ELSE NULL
  END,
  avg_clinical_hours_min_numeric = CASE
    WHEN avg_clinical_hours_text ~ '\d+\s*-\s*\d+' THEN ((regexp_match(replace(avg_clinical_hours_text, ',', ''), '(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)'))[1])::NUMERIC(8,2)
    WHEN avg_clinical_hours_text ~* 'more than|at least|minimum|approx' THEN ((regexp_match(replace(avg_clinical_hours_text, ',', ''), '(\d+(?:\.\d+)?)'))[1])::NUMERIC(8,2)
    WHEN avg_clinical_hours_text ~ '\d+' THEN ((regexp_match(replace(avg_clinical_hours_text, ',', ''), '(\d+(?:\.\d+)?)'))[1])::NUMERIC(8,2)
    ELSE avg_clinical_hours_numeric
  END,
  avg_clinical_hours_max_numeric = CASE
    WHEN avg_clinical_hours_text ~ '\d+\s*-\s*\d+' THEN ((regexp_match(replace(avg_clinical_hours_text, ',', ''), '(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)'))[2])::NUMERIC(8,2)
    WHEN avg_clinical_hours_text ~ '\d+' AND avg_clinical_hours_text !~* 'more than|at least|minimum|approx' THEN ((regexp_match(replace(avg_clinical_hours_text, ',', ''), '(\d+(?:\.\d+)?)'))[1])::NUMERIC(8,2)
    ELSE NULL
  END,
  avg_clinical_hours_qualifier = CASE
    WHEN avg_clinical_hours_text ~ '\d+\s*-\s*\d+' THEN 'range'
    WHEN avg_clinical_hours_text ~* 'more than' THEN 'more_than'
    WHEN avg_clinical_hours_text ~* 'at least|minimum' THEN 'at_least'
    WHEN avg_clinical_hours_text ~* 'about|approximately|approx' THEN 'approximate'
    WHEN avg_clinical_hours_text ~ '\d+' OR avg_clinical_hours_numeric IS NOT NULL THEN 'exact'
    ELSE NULL
  END;

ALTER TABLE public.site_data_programs
  DROP COLUMN IF EXISTS class_size_text,
  DROP COLUMN IF EXISTS class_size_numeric,
  DROP COLUMN IF EXISTS avg_cases_text,
  DROP COLUMN IF EXISTS avg_cases_numeric,
  DROP COLUMN IF EXISTS avg_clinical_hours_text,
  DROP COLUMN IF EXISTS avg_clinical_hours_numeric;
