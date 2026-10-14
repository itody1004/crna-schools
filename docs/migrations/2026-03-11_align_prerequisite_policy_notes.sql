UPDATE public.site_data_programs p
SET prerequisite_policy_note = 'Official FAQ states no specific prerequisite coursework is required for admission, but the program recommends chemistry and physics preparation.'
FROM public.school_programs sp
WHERE p.program_id = sp.id
  AND sp.school_name = 'South College DNP Nurse Anesthesia Program';

UPDATE public.site_data_programs p
SET prerequisite_policy_note = NULL
FROM public.school_programs sp
WHERE p.program_id = sp.id
  AND sp.school_name = 'Texas Wesleyan University Graduate Programs of Nurse Anesthesia';
