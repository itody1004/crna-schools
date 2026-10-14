UPDATE public.site_data_programs AS p
SET gre_requirement_note = CASE sp.school_name
  WHEN 'Boston College William F. Connell School of Nursing Nurse Anesthesia Program'
    THEN 'GRE required; scores must be from within 5 years. Official source does not publish minimum section scores.'
  WHEN 'Bryan College of Health Sciences School of Nurse Anesthesia'
    THEN 'GRE required; official admission requirements page does not publish a minimum score.'
  WHEN 'Carolinas Medical Center Nurse Anesthesia Program/UNCC'
    THEN 'GRE required; minimum combined verbal and quantitative score is 293.'
  WHEN 'Clarkson College Nurse Anesthesia Program'
    THEN 'GRE required; official admission requirements page does not publish a minimum score.'
  WHEN 'East Carolina University College of Nursing Nurse Anesthesia Program'
    THEN 'GRE required; official admission requirements page does not publish a minimum score.'
  WHEN 'Texas Wesleyan University Graduate Programs of Nurse Anesthesia'
    THEN 'GRE required; official admissions materials do not publish a minimum score.'
  WHEN 'The University of Akron Nurse Anesthesia Program'
    THEN 'GRE optional but strongly recommended.'
  ELSE p.gre_requirement_note
END
FROM public.school_programs AS sp
WHERE sp.id = p.program_id
  AND p.gre_requirement IS NOT NULL
  AND (p.gre_requirement_note IS NULL OR btrim(p.gre_requirement_note) = '')
  AND sp.school_name IN (
    'Boston College William F. Connell School of Nursing Nurse Anesthesia Program',
    'Bryan College of Health Sciences School of Nurse Anesthesia',
    'Carolinas Medical Center Nurse Anesthesia Program/UNCC',
    'Clarkson College Nurse Anesthesia Program',
    'East Carolina University College of Nursing Nurse Anesthesia Program',
    'Texas Wesleyan University Graduate Programs of Nurse Anesthesia',
    'The University of Akron Nurse Anesthesia Program'
  );
