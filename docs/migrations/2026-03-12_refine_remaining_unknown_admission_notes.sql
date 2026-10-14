UPDATE public.site_data_programs
SET
  application_open_note = 'Current official DNAP catalog and accreditation pages for Allegheny School of Anesthesia do not publish an active current-cycle application-open date for this program. Duquesne also publishes a separate DNP in Nurse Anesthesia admissions timeline, but that appears distinct from the closing Allegheny School of Anesthesia DNAP program.',
  final_deadline_note = 'Current official DNAP catalog and accreditation pages for Allegheny School of Anesthesia do not publish an active current-cycle application deadline for this program. The official accreditation page states the Allegheny School of Anesthesia DNAP program is voluntarily closing effective 2026-08-31. Duquesne also publishes a separate DNP in Nurse Anesthesia admissions timeline, but that appears distinct from the closing Allegheny School of Anesthesia DNAP program.'
WHERE program_id = 'd00a730e-20d8-42b1-ab54-48de7783ef22';

UPDATE public.site_data_programs
SET
  application_open_note = 'Official bulletin and SONHS DNP handbook publish nurse anesthesia track requirements and curriculum, but no dedicated current-cycle application-open date was found on official University of Miami nursing sources.',
  final_deadline_note = 'Official bulletin and SONHS DNP handbook publish nurse anesthesia track requirements and curriculum, but no dedicated current-cycle application deadline was found on official University of Miami nursing sources.'
WHERE program_id = '36b4d3ef-9f94-44ff-a367-e37fa9f11993';
