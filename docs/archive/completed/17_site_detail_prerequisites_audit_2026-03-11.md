# Site Detail Prerequisites Audit

Date: 2026-03-11

## Summary

- Total `site_data_programs`: `155`
- Programs with at least one prerequisite row: `126`
- Programs with zero prerequisite rows: `29`
- Programs with explicit `has_prerequisite_coursework=false`: `5`
- Effective unresolved zero-prerequisite programs: `24`
- Total prerequisite rows: `361`

Coverage:

- Course-row coverage: `126 / 155 = 81.3%`
- Effective prerequisite coverage including explicit `no prerequisite coursework` policy: `131 / 155 = 84.5%`

## Provenance Integrity

- `page_current_id IS NULL`: `0`
- dangling `page_current_id`: `0`

`site_detail_prerequisites` provenance linkage is currently clean.

## Policy Layer

`has_prerequisite_coursework` is now the top-level prerequisite policy flag.

- `true`: `126`
- `false`: `5`
- `NULL`: `24`

Programs explicitly marked `has_prerequisite_coursework=false`:

- `Franciscan Missionaries of Our Lady University Nurse Anesthesia Program`
- `Rush University College of Nursing Nurse Anesthesia Program`
- `The Ohio State University College of Nursing DNP Program—Nurse Anesthesia Track`
- `The University of Tulsa Nurse Anesthesia Program`
- `University of Nevada Las Vegas Nurse Anesthesia Program`

Interpretation:

- `false` means the school explicitly states that no specific prerequisite coursework is required.
- `true` includes both required and recommended course frameworks.
- `NULL` means current official source coverage does not let us confirm the policy.

## Requirement Level Distribution

| level | rows |
| --- | ---: |
| `required` | `327` |
| `recommended` | `34` |
| `not_required` | `0` |

`not_required` prerequisite rows were removed from the detail table and promoted to program-level policy where applicable.

## Data Richness

| measure | rows |
| --- | ---: |
| with `min_grade` | `188` |
| with `min_credits` | `100` |
| with `lab_required = true` | `31` |

## Subject Distribution

| subject_key | rows | programs |
| --- | ---: | ---: |
| `statistics` | `92` | `92` |
| `chemistry_general` | `51` | `51` |
| `chemistry_organic_or_biochemistry` | `32` | `32` |
| `anatomy_physiology` | `28` | `28` |
| `research` | `20` | `20` |
| `microbiology` | `19` | `19` |
| `pharmacology` | `18` | `18` |
| `physiology` | `16` | `16` |
| `anatomy` | `15` | `15` |
| `health_assessment` | `14` | `14` |
| `pathophysiology` | `11` | `11` |
| `chemistry_flexible` | `10` | `10` |
| `physics` | `9` | `9` |
| `chemistry_organic` | `8` | `8` |
| `biochemistry` | `5` | `5` |
| `biology` | `5` | `5` |
| `writing` | `4` | `4` |
| `algebra` | `1` | `1` |
| `chemistry_physics` | `1` | `1` |
| `social_science` | `1` | `1` |
| `upper_level_science_math` | `1` | `1` |

`subject_key='other'` rows are now `0`.

## Other Promotion Outcome

This pass promoted previously ambiguous `other` rows into first-class keys where the underlying concept was stable:

- `biology`
- `writing`
- `social_science`
- `upper_level_science_math`
- `chemistry_flexible`
- `chemistry_physics`

This improved cross-program comparability while still keeping program-level policy outside the detail table.

## Duplicate Cleanup Outcome

Grouped by `(program_id, subject_key, source_url)`, duplicate groups are now `0`.

`Professional University Dr. Carlos J. Borrero Ríos` was the only true duplicate cleanup target in this pass and is now resolved.

## Coverage Risk

Programs with zero prerequisite rows: `29`

Breakdown:

| status | count |
| --- | ---: |
| `ready` | `16` |
| `needs_followup` | `13` |

Programs with exactly one prerequisite row: `30`

Breakdown:

| status | count |
| --- | ---: |
| `ready` | `18` |
| `needs_followup` | `12` |

The more useful unresolved gap is the set of programs with zero prerequisite rows and no explicit `false` policy.

- Effective unresolved zero-prerequisite programs: `24`
- `ready`: `13`
- `needs_followup`: `11`

## Effective Zero-Prerequisite Programs

These programs currently have no prerequisite rows and are not covered by explicit `has_prerequisite_coursework=false`.

- Bellarmine University Juneja Nurse Anesthesia Program
- Drexel University Nurse Anesthesia Program
- Emory University Doctor of Nursing Practice Nurse Anesthesia Program
- Hofstra-Northwell Graduate Program in Nurse Anesthesia
- Independence Health System School of Anesthesia at St Vincent College
- Kaiser Permanente School of Anesthesia California State University Fullerton
- Louisiana State University Health Sciences Center (LSUHSC) School of Nursing Nurse Anesthesia Option
- Missouri State University School of Anesthesia
- Northwestern State University Nurse Anesthesia Program
- Ohio University-OhioHealth Grant Medical Center Nurse Anesthesia Program
- Providence Sacred Heart Medical Center Gonzaga University Nurse Anesthesia Program
- Rutgers School of Nursing Anesthesia Program
- Samuel Merritt University Doctor of Nurse Anesthesia Practice Program
- The University of Arizona College of Nursing Nurse Anesthesiology Program
- The University of Iowa College of Nursing Anesthesia Nursing Program
- The University of Tennessee at Chattanooga /Erlanger Health System Nurse Anesthesia Concentration
- The University of Tennessee College of Nursing Nurse Anesthesia Concentration
- The University of Tennessee Health Science Center College of Nursing Nurse Anesthesiology Concentration
- University at Buffalo State University of New York Nurse Anesthetist Program
- University of Minnesota School of Nursing Nurse Anesthesia Area of Study
- University of Illinois Chicago Nurse Anesthesia Program
- University of Kansas Nurse Anesthesia Program
- West Virginia University Nurse Anesthesia Program
- Westminster University School of Nursing and Health Sciences Doctor of Nursing- Nurse Anesthesia

## Recommended Cleanup Order

1. Fill prerequisite rows for the `13 ready` programs still in the effective-zero list.
2. Then work through the `11 needs_followup` programs in the effective-zero list.
3. Revisit low-frequency promoted keys only if they begin to accumulate enough rows to justify additional normalization.
