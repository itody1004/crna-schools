# Site Data Audit

Date: 2026-03-11

## Scope

- Total `school_programs`: `155`
- Total `site_data_programs`: `155`
- Audit target: all rows in `public.site_data_programs`

## Followup Status Summary

| status | count |
| --- | ---: |
| `ready` | 104 |
| `needs_followup` | 50 |
| `needs_browser` | 1 |

## Core Field Definition

This audit treats the following fields as core:

- `application_open`
- `final_deadline`
- `cohort_start_term`
- `gpa_min`
- `gre_requirement`
- `english_requirement`
- `icu_years_min`
- `recommendation_count`
- `duration_months`

## Missing Counts By Field

| field | missing |
| --- | ---: |
| `science_gpa_min` | 86 |
| `application_open` | 74 |
| `credits` | 24 |
| `english_requirement` (`NULL` or `unknown`) | 21 |
| `recommendation_count` | 18 |
| `final_deadline` | 15 |
| `duration_months` | 9 |
| `cohort_start_term` | 8 |
| `gpa_min` | 5 |
| `icu_years_min` | 3 |
| `gre_requirement` | 0 |

## Unknown / Null Summary

| check | count |
| --- | ---: |
| `gre_requirement = 'unknown' OR NULL` | 0 |
| `english_requirement = 'unknown' OR NULL` | 21 |
| `science_gpa_min IS NULL` | 86 |
| `credits IS NULL` | 24 |
| `application_open IS NULL` | 74 |
| `final_deadline IS NULL` | 15 |

## Needs Browser

Only one program is still marked `needs_browser`:

| program | application_open | final_deadline |
| --- | --- | --- |
| Johns Hopkins School of Nursing DNP Nurse Anesthesia Program | `NULL` | `2026-09-01` |

This should be normalized later to either `ready` or `needs_followup`.

## Highest Priority Core-Field Gaps

These are the highest-value cleanup targets because they have the most missing core fields.

| program | missing core count | missing core fields | current status |
| --- | ---: | --- | --- |
| The University of Scranton Nurse Anesthesia Program | 5 | `application_open`, `cohort_start_term`, `recommendation_count`, `duration_months`, `english_requirement` | `needs_followup` |
| Rocky Vista University Doctor of Nurse Anesthesia Practice Program | 4 | `application_open`, `final_deadline`, `duration_months`, `english_requirement` | `needs_followup` |
| University of Louisville Nurse Anesthesia Program | 4 | `application_open`, `recommendation_count`, `duration_months`, `english_requirement` | `ready` |
| Allegheny School of Anesthesia | 3 | `application_open`, `final_deadline`, `cohort_start_term` | `needs_followup` |
| Carson Newman University Nurse Anesthesiology Program | 3 | `application_open`, `final_deadline`, `recommendation_count` | `ready` |
| Frances Payne Bolton School of Nursing Program of Nurse Anesthesia Case Western Reserve University | 3 | `application_open`, `gpa_min`, `english_requirement` | `ready` |
| Keiser University Nurse Anesthesia Program | 3 | `application_open`, `final_deadline`, `cohort_start_term` | `needs_followup` |
| Missouri State University School of Anesthesia | 3 | `gpa_min`, `icu_years_min`, `recommendation_count` | `needs_followup` |
| The Ohio State University College of Nursing DNP Program—Nurse Anesthesia Track | 3 | `cohort_start_term`, `recommendation_count`, `duration_months` | `needs_followup` |
| The University of Arizona College of Nursing Nurse Anesthesiology Program | 3 | `application_open`, `recommendation_count`, `english_requirement` | `needs_followup` |
| The University of Tennessee College of Nursing Nurse Anesthesia Concentration | 3 | `application_open`, `recommendation_count`, `duration_months` | `needs_followup` |
| The University of Tennessee Health Science Center College of Nursing Nurse Anesthesiology Concentration | 3 | `recommendation_count`, `duration_months`, `english_requirement` | `needs_followup` |
| University Health Truman Medical Center School of Nurse Anesthesia | 3 | `application_open`, `final_deadline`, `recommendation_count` | `needs_followup` |
| University of Evansville Nurse Anesthesia Program | 3 | `application_open`, `recommendation_count`, `english_requirement` | `ready` |

## English Requirement Unknown / Null

These programs still need English requirement confirmation or normalization:

- Baylor College of Medicine Doctor of Nursing Practice Program-Nurse Anesthesia
- Cedar Crest College Nurse Anesthesia Program
- Charleston Area Medical Center/University of Charleston Doctorate of Nurse Anesthesia Practice Program
- Delaware Nurse Anesthesiology Program at ChristianaCare and Wilmington University
- Drexel University Nurse Anesthesia Program
- Edgewood University Nurse Anesthesia Program
- Emory University Doctor of Nursing Practice Nurse Anesthesia Program
- Frances Payne Bolton School of Nursing Program of Nurse Anesthesia Case Western Reserve University
- George Fox University Nurse Anesthesia Program
- Idaho State University Nurse Anesthesia Program
- Professional University Dr. Carlos J. Borrero Ríos
- Rocky Vista University Doctor of Nurse Anesthesia Practice Program
- The University of Akron Nurse Anesthesia Program
- The University of Arizona College of Nursing Nurse Anesthesiology Program
- The University of Scranton Nurse Anesthesia Program
- The University of Tennessee at Chattanooga /Erlanger Health System Nurse Anesthesia Concentration
- The University of Tennessee Health Science Center College of Nursing Nurse Anesthesiology Concentration
- Uniformed Services University of the Health Sciences Daniel K. Inouye Graduate School of Nursing Nurse Anesthesia Program
- University of Evansville Nurse Anesthesia Program
- University of Louisville Nurse Anesthesia Program
- Wayne State University Eugene Applebaum College of Pharmacy and Health Sciences

## Recommended Cleanup Order

1. Normalize `site_followup_status='needs_browser'` for Johns Hopkins.
2. Close the highest-priority core-field gaps above, starting with Scranton, Rocky Vista, Louisville, Missouri State.
3. Resolve the 21 `english_requirement` unknown/null rows.
4. Decide whether `application_open` should remain optional in the long term, because it is currently missing in 74 programs.
5. Decide whether `science_gpa_min` is truly a required comparison field, because it is missing in 86 programs.
