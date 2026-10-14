UPDATE public.site_data_programs
SET
  application_open = DATE '2026-03-01',
  application_open_note = 'Fixed-cycle admissions. The official admissions page publishes Application Opens: March 1, 2026 for the 2027 cohort.',
  final_deadline_note = 'Fixed-cycle admissions. The official admissions page publishes milestone dates for application open, offers, and orientation, but no exact submission deadline.'
WHERE program_id = 'a0c3b8f6-b61c-49db-a22f-f9581c6d75ba';

UPDATE public.site_data_programs
SET
  application_open_note = 'Fixed-cycle admissions. The official Jefferson admissions page states the application for admission is currently closed and asks applicants to join the mailing list for notification when the next application period opens.',
  final_deadline_note = 'Fixed-cycle admissions. The official Jefferson admissions page does not currently publish exact application open or deadline dates, but it clearly indicates a closed application cycle rather than rolling admissions.'
WHERE program_id = '3b135c61-8ae7-4c66-a6c4-f41348da51f6';
