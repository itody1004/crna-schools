ALTER TABLE public.site_data_programs
  ADD COLUMN IF NOT EXISTS has_prerequisite_coursework BOOLEAN NULL;

ALTER TABLE public.site_data_programs
  ADD COLUMN IF NOT EXISTS prerequisite_policy_note TEXT NULL;

-- Promote `other` rows into first-class subject keys where the requirement is still
-- about coursework, not about a program-level policy.

UPDATE public.site_detail_prerequisites p
SET subject_key = 'upper_level_science_math'
FROM public.school_programs sp
WHERE p.program_id = sp.id
  AND p.subject_key = 'other'
  AND sp.school_name = 'Barry University College of Health Professions and Medical Sciences - Nurse Anesthesiology Programs';

UPDATE public.site_detail_prerequisites p
SET subject_key = 'writing'
FROM public.school_programs sp
WHERE p.program_id = sp.id
  AND p.subject_key = 'other'
  AND sp.school_name IN (
    'Cleveland Clinic Foundation Frances Payne Bolton School of Nursing Case Western Reserve University School of Nurse Anesthesia',
    'University of Texas at Tyler Nurse Anesthesia Program',
    'University of California Davis Nurse Anesthesia Program'
  )
  AND (
    p.equivalency_note ILIKE '%writing%'
    OR p.equivalency_note ILIKE '%English composition%'
    OR p.note ILIKE '%writing%'
  );

UPDATE public.site_detail_prerequisites p
SET subject_key = 'social_science'
FROM public.school_programs sp
WHERE p.program_id = sp.id
  AND p.subject_key = 'other'
  AND sp.school_name = 'University of California Davis Nurse Anesthesia Program'
  AND p.equivalency_note ILIKE '%social science%';

UPDATE public.site_detail_prerequisites p
SET subject_key = 'biology'
FROM public.school_programs sp
WHERE p.program_id = sp.id
  AND p.subject_key = 'other'
  AND sp.school_name IN (
    'Fairfield University Nurse Anesthesia Program',
    'George Fox University Nurse Anesthesia Program',
    'La Roche University Nurse Anesthesia Program',
    'University of Southern California (USC) Program of Nurse Anesthesia Department of Anesthesiology Keck School of Medicine',
    'Villanova University Doctor of Nursing Practice (DNP) Nurse Anesthesia Program'
  )
  AND (
    p.equivalency_note ILIKE '%biology%'
    OR p.equivalency_note ILIKE '%Microbiology%'
    OR p.equivalency_note ILIKE '%Anatomy%'
  );

UPDATE public.site_detail_prerequisites p
SET subject_key = 'writing'
FROM public.school_programs sp
WHERE p.program_id = sp.id
  AND p.subject_key = 'other'
  AND sp.school_name = 'University of Southern California (USC) Program of Nurse Anesthesia Department of Anesthesiology Keck School of Medicine'
  AND p.equivalency_note ILIKE '%English%';

UPDATE public.site_detail_prerequisites p
SET subject_key = 'chemistry_flexible'
FROM public.school_programs sp
WHERE p.program_id = sp.id
  AND p.subject_key = 'other'
  AND sp.school_name IN (
    'Columbia University School of Nursing Program in Nurse Anesthesia',
    'Doctor of Nurse Anesthesia Practice Program School of Nursing at Georgetown University',
    'East Carolina University College of Nursing Nurse Anesthesia Program',
    'Florida Gulf Coast University Nurse Anesthesiology Program',
    'Florida International University Nicole Wertheim College of Nursing and Health Sciences Anesthesiology Nursing Program',
    'Florida State University Nurse Anesthesia Program',
    'Loma Linda University School of Nursing Nurse Anesthesia Concentration',
    'Mary Baldwin University Nurse Anesthesiology Program',
    'Minneapolis School of Anesthesia'
  );

UPDATE public.site_detail_prerequisites p
SET subject_key = 'chemistry_physics'
FROM public.school_programs sp
WHERE p.program_id = sp.id
  AND p.subject_key = 'other'
  AND sp.school_name = 'Franciscan Healthcare School of Anesthesia';

-- Move policy-level or degree-level prerequisites out of the detail table.

UPDATE public.site_data_programs p
SET
  has_prerequisite_coursework = FALSE,
  prerequisite_policy_note = 'Official admissions page states no undergraduate prerequisite courses are required to apply.'
FROM public.school_programs sp
WHERE p.program_id = sp.id
  AND sp.school_name = 'Rush University College of Nursing Nurse Anesthesia Program';

UPDATE public.site_data_programs p
SET
  prerequisite_policy_note = 'Official FAQ states no specific prerequisite coursework is required for admission, but the program recommends chemistry and physics preparation.'
FROM public.school_programs sp
WHERE p.program_id = sp.id
  AND sp.school_name = 'South College DNP Nurse Anesthesia Program';

UPDATE public.site_data_programs p
SET
  has_prerequisite_coursework = FALSE,
  prerequisite_policy_note = 'Official admissions FAQ states there is no specific course or major required to apply.'
FROM public.school_programs sp
WHERE p.program_id = sp.id
  AND sp.school_name = 'The Ohio State University College of Nursing DNP Program—Nurse Anesthesia Track';

UPDATE public.site_data_programs p
SET
  has_prerequisite_coursework = FALSE,
  prerequisite_policy_note = 'Official program page states no prerequisite courses are required for admission.'
FROM public.school_programs sp
WHERE p.program_id = sp.id
  AND sp.school_name = 'University of Nevada Las Vegas Nurse Anesthesia Program';

UPDATE public.site_data_programs p
SET
  prerequisite_policy_note = NULL
FROM public.school_programs sp
WHERE p.program_id = sp.id
  AND sp.school_name = 'Texas Wesleyan University Graduate Programs of Nurse Anesthesia';

UPDATE public.site_data_programs p
SET
  has_prerequisite_coursework = FALSE,
  prerequisite_policy_note = 'Official bulletin names BSN degree and accreditation requirements but does not name specific prerequisite courses.'
FROM public.school_programs sp
WHERE p.program_id = sp.id
  AND sp.school_name = 'The University of Tulsa Nurse Anesthesia Program';

DELETE FROM public.site_detail_prerequisites p
USING public.school_programs sp
WHERE p.program_id = sp.id
  AND p.subject_key = 'other'
  AND sp.school_name IN (
    'Rush University College of Nursing Nurse Anesthesia Program',
    'South College DNP Nurse Anesthesia Program',
    'Texas Wesleyan University Graduate Programs of Nurse Anesthesia',
    'The Ohio State University College of Nursing DNP Program—Nurse Anesthesia Track',
    'The University of Tulsa Nurse Anesthesia Program',
    'University of Nevada Las Vegas Nurse Anesthesia Program'
  );

-- Recompute upper-level prerequisite coursework flag.
UPDATE public.site_data_programs
SET has_prerequisite_coursework = NULL
WHERE has_prerequisite_coursework IS TRUE;

UPDATE public.site_data_programs p
SET has_prerequisite_coursework = TRUE
WHERE EXISTS (
  SELECT 1
  FROM public.site_detail_prerequisites pr
  WHERE pr.program_id = p.program_id
);

-- Clean true duplicate prerequisite rows for Professional University.
DELETE FROM public.site_detail_prerequisites p
USING (
  SELECT id
  FROM (
    SELECT
      p.id,
      ROW_NUMBER() OVER (
        PARTITION BY p.program_id, p.subject_key, p.source_url
        ORDER BY p.created_at DESC, p.id DESC
      ) AS rn
    FROM public.site_detail_prerequisites p
    JOIN public.school_programs sp
      ON sp.id = p.program_id
    WHERE sp.school_name = 'Professional University Dr. Carlos J. Borrero Ríos'
  ) ranked
  WHERE rn > 1
) doomed
WHERE p.id = doomed.id;
