ALTER TABLE public.site_data_programs
  ADD COLUMN application_open DATE NULL,
  ADD COLUMN final_deadline DATE NULL;

UPDATE public.site_data_programs
SET application_open = application_open_text::date
WHERE application_open IS NULL
  AND application_open_text ~ '^\d{4}-\d{2}-\d{2}$';

UPDATE public.site_data_programs
SET final_deadline = final_deadline_text::date
WHERE final_deadline IS NULL
  AND final_deadline_text ~ '^\d{4}-\d{2}-\d{2}$';

UPDATE public.site_data_programs
SET
  final_deadline = make_date(
    CASE
      WHEN interview_start_date IS NOT NULL THEN EXTRACT(YEAR FROM interview_start_date)::INT
      WHEN cohort_start_date IS NOT NULL THEN
        CASE
          WHEN make_date(
            EXTRACT(YEAR FROM cohort_start_date)::INT,
            split_part(final_deadline_text, '-', 1)::INT,
            split_part(final_deadline_text, '-', 2)::INT
          ) < cohort_start_date
            THEN EXTRACT(YEAR FROM cohort_start_date)::INT
          ELSE EXTRACT(YEAR FROM cohort_start_date)::INT - 1
        END
      ELSE EXTRACT(YEAR FROM CURRENT_DATE)::INT
    END,
    split_part(final_deadline_text, '-', 1)::INT,
    split_part(final_deadline_text, '-', 2)::INT
  ),
  final_deadline_note = CASE
    WHEN final_deadline_note IS NULL OR final_deadline_note = ''
      THEN 'Original recurring month-day source value: ' || final_deadline_text || '.'
    WHEN final_deadline_note LIKE '%' || final_deadline_text || '%'
      THEN final_deadline_note
    ELSE final_deadline_note || ' Original recurring month-day source value: ' || final_deadline_text || '.'
  END
WHERE final_deadline IS NULL
  AND final_deadline_text ~ '^\d{2}-\d{2}$';

UPDATE public.site_data_programs
SET
  application_open = make_date(
    CASE
      WHEN final_deadline IS NOT NULL THEN EXTRACT(YEAR FROM final_deadline)::INT
      WHEN interview_start_date IS NOT NULL THEN EXTRACT(YEAR FROM interview_start_date)::INT
      WHEN cohort_start_date IS NOT NULL THEN
        CASE
          WHEN make_date(
            EXTRACT(YEAR FROM cohort_start_date)::INT,
            split_part(application_open_text, '-', 1)::INT,
            split_part(application_open_text, '-', 2)::INT
          ) < cohort_start_date
            THEN EXTRACT(YEAR FROM cohort_start_date)::INT
          ELSE EXTRACT(YEAR FROM cohort_start_date)::INT - 1
        END
      ELSE EXTRACT(YEAR FROM CURRENT_DATE)::INT
    END,
    split_part(application_open_text, '-', 1)::INT,
    split_part(application_open_text, '-', 2)::INT
  ),
  application_open_note = CASE
    WHEN application_open_note IS NULL OR application_open_note = ''
      THEN 'Original recurring month-day source value: ' || application_open_text || '.'
    WHEN application_open_note LIKE '%' || application_open_text || '%'
      THEN application_open_note
    ELSE application_open_note || ' Original recurring month-day source value: ' || application_open_text || '.'
  END
WHERE application_open IS NULL
  AND application_open_text ~ '^\d{2}-\d{2}$';

ALTER TABLE public.site_data_programs
  DROP COLUMN application_open_text,
  DROP COLUMN final_deadline_text,
  DROP COLUMN nce_overall_pass_rate_numeric;

ALTER TABLE public.site_data_programs
  RENAME COLUMN gpa_min_numeric TO gpa_min;

ALTER TABLE public.site_data_programs
  RENAME COLUMN science_gpa_min_numeric TO science_gpa_min;

ALTER TABLE public.site_data_programs
  RENAME COLUMN icu_years_min_numeric TO icu_years_min;

ALTER TABLE public.site_data_programs
  RENAME COLUMN recommendation_count_numeric TO recommendation_count;

ALTER TABLE public.site_data_programs
  RENAME COLUMN credits_numeric TO credits;

ALTER TABLE public.site_data_programs
  RENAME COLUMN duration_months_numeric TO duration_months;

ALTER TABLE public.site_data_programs
  RENAME COLUMN attrition_rate_numeric TO attrition_rate;

ALTER TABLE public.site_data_programs
  RENAME COLUMN employment_rate_numeric TO employment_rate;

ALTER TABLE public.site_data_programs
  RENAME COLUMN nce_first_time_pass_rate_numeric TO nce_first_time_pass_rate;

ALTER TABLE public.site_data_programs
  RENAME COLUMN gre_requirement_level TO gre_requirement;

ALTER TABLE public.site_data_programs
  RENAME COLUMN shadowing_requirement_level TO shadowing_requirement;

ALTER TABLE public.site_data_programs
  RENAME COLUMN shadowing_hours_numeric TO shadowing_hours;

ALTER TABLE public.site_data_programs
  RENAME COLUMN class_size_min_numeric TO class_size_min;

ALTER TABLE public.site_data_programs
  RENAME COLUMN class_size_max_numeric TO class_size_max;

ALTER TABLE public.site_data_programs
  RENAME COLUMN gre_min_total_numeric TO gre_min_total;

ALTER TABLE public.site_data_programs
  RENAME COLUMN gre_min_verbal_numeric TO gre_min_verbal;

ALTER TABLE public.site_data_programs
  RENAME COLUMN gre_min_quantitative_numeric TO gre_min_quantitative;

ALTER TABLE public.site_data_programs
  RENAME COLUMN gre_min_writing_numeric TO gre_min_writing;

ALTER TABLE public.site_data_programs
  RENAME COLUMN gre_valid_within_years_numeric TO gre_valid_within_years;

ALTER TABLE public.site_data_programs
  RENAME CONSTRAINT site_data_programs_gre_requirement_level_check TO site_data_programs_gre_requirement_check;

ALTER TABLE public.site_data_programs
  RENAME CONSTRAINT site_data_programs_shadowing_requirement_level_check TO site_data_programs_shadowing_requirement_check;
