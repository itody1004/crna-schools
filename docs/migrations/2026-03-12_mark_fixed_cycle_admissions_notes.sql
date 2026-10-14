UPDATE public.site_data_programs
SET
  application_open_note = 'Fixed-cycle admissions. The official admissions page says the application opens in Spring 2025 for the 2026 cohort, but no exact day is published.',
  final_deadline_note = 'Fixed-cycle admissions. No exact application deadline is published on the official admissions page for the 2026 cohort. The page only publishes interview timing and offer/orientation milestones.'
WHERE program_id = 'a0c3b8f6-b61c-49db-a22f-f9581c6d75ba';

UPDATE public.site_data_programs
SET
  application_open_note = 'Fixed-cycle admissions. Official OHSU program pages state the application will reopen in Aug. 2026; an exact opening date is not yet published.',
  final_deadline_note = 'Fixed-cycle admissions. OHSU admissions currently shows the last published Nurse Anesthesia deadline for the Summer 2026 cohort as Oct. 10, 2025. The program and requirements pages separately state the application will reopen in Aug. 2026 for the next cycle, so the next-cycle final deadline is not yet published.'
WHERE program_id = 'f0f3e09c-9add-41b2-9638-bd47f95c0bd9';

UPDATE public.site_data_programs
SET
  application_open_note = 'Fixed-cycle admissions. Official program page states the Summer 2026 cohort is now closed. Next-cycle open date is not yet published.',
  final_deadline_note = 'Fixed-cycle admissions. Official program page states the Summer 2026 cohort is now closed. Next-cycle deadline is not yet published.'
WHERE program_id = '28c70636-e201-4dd7-8a9e-443987519b5e';

UPDATE public.site_data_programs
SET
  application_open_note = 'Fixed-cycle admissions. The CRNA admissions page currently shows the last published cycle as Summer 2026 with application open 2025-07-15 and close 2025-09-04. Summer 2027 interview dates are noted as forthcoming, so the next cycle open date is not yet posted.',
  final_deadline_note = 'Fixed-cycle admissions. The CRNA admissions page currently shows the last published cycle as Summer 2026 with application open 2025-07-15 and close 2025-09-04. Summer 2027 interview dates are noted as forthcoming, so the next cycle close date is not yet posted.'
WHERE program_id = '6e31b588-9852-4d6d-a438-fc5ff27009df';

UPDATE public.site_data_programs
SET
  application_open_note = 'Fixed-cycle admissions. Official University Health program overview publishes only that the application deadline is in August preceding a summer start; a separate application-open date is not posted.',
  final_deadline_note = 'Fixed-cycle admissions. Official University Health program overview states the application deadline is in August preceding a summer start, but does not publish an exact date.'
WHERE program_id = 'b61cc952-8eb5-438a-84f4-2a2c7b49a783';
