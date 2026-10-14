BEGIN;

INSERT INTO ops.program_name_aliases (
  source,
  alias_raw,
  alias_norm,
  state_code,
  program_id,
  match_method,
  confidence,
  manual_locked,
  active,
  note
)
VALUES
  ('coa_table', 'Baylor College of Medicine Doctor of Nursing PracticeProgram-Nurse Anesthesia', 'baylorcollegeofmedicinedoctorofnursingpracticeprogramnurseanesthesia', '', '2b87e269-971a-450b-88d5-e62bde791f5f', 'manual', 1.000, TRUE, TRUE, '2026-03-06 manual backfill'),
  ('coa_table', 'Westminster University School of Nursing and Health Sciences Doctor of Nursing- Nurse Anesthesia', 'westminsteruniversityschoolofnursingandhealthsciencesdoctorofnursingnurseanesthesia', '', 'e619588c-fde1-4d11-9a59-c8a297b01acf', 'manual', 1.000, TRUE, TRUE, '2026-03-06 manual backfill'),
  ('coa_table', 'Edgewood College Nurse Anesthesia Program', 'edgewoodcollegenurseanesthesiaprogram', '', 'a3e14a8b-eb54-481e-a91e-58584c686a3d', 'manual', 1.000, TRUE, TRUE, '2026-03-06 manual backfill'),
  ('coa_table', 'Endeavor Health School of Nurse Anesthesia, DePaul University (formerly Northshore University HealthSystem School of Nurse Anesthesia DePaul University)', 'endeavorhealthschoolofnurseanesthesiadepauluniversityformerlynorthshoreuniversityhealthsystemschoolofnurseanesthesiadepauluniversity', '', '6a9bdfd4-579a-4aa5-b48a-01a336a78dde', 'manual', 1.000, TRUE, TRUE, '2026-03-06 manual backfill'),
  ('coa_table', 'Excela Health School of Anesthesia', 'excelahealthschoolofanesthesia', '', '0a646fc9-0c9c-4450-a3f2-150ea6470c10', 'manual', 1.000, TRUE, TRUE, '2026-03-06 manual backfill'),
  ('coa_table', 'Hunter- Bellevue School of Nursing Anesthesia Program', 'hunterbellevueschoolofnursinganesthesiaprogram', '', 'a59db873-fb06-4eaf-ae52-4963eab2cc6b', 'manual', 1.000, TRUE, TRUE, '2026-03-06 manual backfill'),
  ('coa_table', 'Marian University Nurse Anesthesia Program Leighton School of Nursing Anesthesia Program', 'marianuniversitynurseanesthesiaprogramleightonschoolofnursinganesthesiaprogram', '', '00d10aec-1146-484c-891b-d687ad2ccdcd', 'manual', 1.000, TRUE, TRUE, '2026-03-06 manual backfill'),
  ('coa_table', 'Mayo Clinic College of Medicine, Mayo School of Health Sciences, Nurse Anesthesia Graduate Programs', 'mayocliniccollegeofmedicinemayoschoolofhealthsciencesnurseanesthesiagraduateprograms', '', 'c6e547f6-4b62-47e0-b095-9bf54478bdb0', 'manual', 1.000, TRUE, TRUE, '2026-03-06 manual backfill'),
  ('coa_table', 'Augusta University Nurse Anesthesia Program', 'augustauniversitynurseanesthesiaprogram', '', '749b0940-a326-4faf-8473-9f402ad8272e', 'manual', 1.000, TRUE, TRUE, '2026-03-06 manual backfill'),
  ('coa_table', 'Roseman University of Health Sciences Nurse Anesthesia Program', 'rosemanuniversityofhealthsciencesnurseanesthesiaprogram', '', 'b22f6bd2-3fff-4424-bdeb-49256322b088', 'manual', 1.000, TRUE, TRUE, '2026-03-06 manual backfill'),
  ('coa_table', 'Samuel Merritt University Program of Nurse Anesthesia', 'samuelmerrittuniversityprogramofnurseanesthesia', '', '322b6ada-5874-4773-b371-1c4d9fcbc1cd', 'manual', 1.000, TRUE, TRUE, '2026-03-06 manual backfill'),
  ('coa_table', 'The University of Arizona College of Nursing Nurse Anesthesia Program', 'theuniversityofarizonacollegeofnursingnurseanesthesiaprogram', '', '0ce140c3-6213-4345-a3ae-0b964d821be3', 'manual', 1.000, TRUE, TRUE, '2026-03-06 manual backfill'),
  ('coa_table', 'The University of California Davis Nurse Anesthesia Program, Sacramento, CA', 'theuniversityofcaliforniadavisnurseanesthesiaprogramsacramentoca', '', '2369cb4c-c2f7-454a-93e1-95a3fcf6a6c4', 'manual', 1.000, TRUE, TRUE, '2026-03-06 manual backfill'),
  ('coa_table', 'The University of Texas Health Science Center at San Antonio Nurse Anesthesia Program', 'theuniversityoftexashealthsciencecenteratsanantonionurseanesthesiaprogram', '', '5ab6a9c7-0e0f-4065-bc83-4f8a5ef6c496', 'manual', 1.000, TRUE, TRUE, '2026-03-06 manual backfill'),
  ('coa_table', 'University of Miami School of Nursing & Health Studies Nurse Anesthesia Program', 'universityofmiamischoolofnursinghealthstudiesnurseanesthesiaprogram', '', 'aa5ef8a5-da7f-4f88-89df-9c6fecf41720', 'manual', 1.000, TRUE, TRUE, '2026-03-06 manual backfill'),
  ('coa_table', 'University of South Carolina Prisma Helth Graduate Program in Nurse Anesthesia', 'universityofsouthcarolinaprismahelthgraduateprograminnurseanesthesia', '', '6c69f0a0-b116-42ff-a0e2-8f96b028723d', 'manual', 1.000, TRUE, TRUE, '2026-03-06 manual backfill'),
  ('coa_table', 'University of Wisconsin-Oshkosh College of Nursing Certified Nurse Anesthetist Emphasis', 'universityofwisconsinoshkoshcollegeofnursingcertifiednurseanesthetistemphasis', '', '55c3a488-4b69-4984-81a9-47f7904a7ad7', 'manual', 1.000, TRUE, TRUE, '2026-03-06 manual backfill'),
  ('coa_table', 'Old Dominion University School of Nursing Nurse Anesthesia Program', 'olddominionuniversityschoolofnursingnurseanesthesiaprogram', '', 'ec0a56c5-6c44-4480-9a41-0826a76d683f', 'manual', 1.000, TRUE, TRUE, '2026-03-06 manual backfill'),
  ('coa_table', 'Charleston Area Medical CenterSchool of Nurse Anesthesia', 'charlestonareamedicalcenterschoolofnurseanesthesia', '', '4f26150f-7459-47ab-8529-db50875aea98', 'manual', 1.000, TRUE, TRUE, '2026-03-06 manual backfill')
ON CONFLICT (source, alias_norm, state_code)
DO UPDATE SET
  alias_raw = EXCLUDED.alias_raw,
  program_id = EXCLUDED.program_id,
  match_method = EXCLUDED.match_method,
  confidence = EXCLUDED.confidence,
  manual_locked = EXCLUDED.manual_locked,
  active = EXCLUDED.active,
  note = EXCLUDED.note,
  last_seen_at = NOW();

COMMIT;
