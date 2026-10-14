# site_data 수집 설계

## 1. 목적

학교 공식 홈페이지 데이터는 `school_search`나 `coa`를 대체하지 않는다.

- `school_search`
  - 외부 카탈로그/기본 구조 source
- `coa`
  - accreditation source
- `site_data`
  - 학교 홈페이지에서 사람이 확인해 확정한 보강 데이터

핵심 원칙:
- `school`, `coa`, `site`는 섞지 않는다.
- 세 축은 모두 `public.school_programs.id`로만 연결한다.
- 학교 사이트는 자동 추출로 완결하지 않는다.
- 초기 데이터는 수동 검수 중심으로 쌓는다.
- 코드는 페이지 수집, snapshot 비교, 보조 분석만 담당한다.

## 2. 최종 테이블

- `public.site_data_programs`
  - 학교 홈페이지 기준 수동 확정 메인 테이블
  - verified 데이터가 있는 학교만 row를 가진다
  - 원문/raw를 담지 않고, 사람이 정리한 최종 표시값과 companion numeric/date 값만 담는다
  - `site_followup_status` 하나만 별도 두어 추후 `needs_browser`, `parse_failed`, `json_only`, `needs_followup` 같은 후속 작업 상태를 표시한다
- `public.site_detail_certifications`
  - BLS/ACLS/PALS/CCRN row
- `public.site_detail_prerequisites`
  - 선수과목 row
- `public.site_detail_english_scores`
  - 영어 시험/점수 row
- `public.site_detail_cost_items`
  - resident/non-resident, cadence, delivery별 비용 row
- `public.site_data_pages_current`
  - seed/discovered URL 최신본
- `public.site_data_page_snapshots`
  - 페이지 HTML/text 이력

## 3. site_data_programs

`site_data_programs`는 프로그램당 1행의 최종 정제본이다.
원문과 수집 상태는 `site_data_pages_current`, `site_data_page_snapshots`에 남기고, 여기에는 사람이 확정한 표시값과 companion numeric/date만 저장한다.
placeholder row는 만들지 않는다.

주요 컬럼 묶음:

- `program_id`
- `program_name`
- `site_followup_status`
- `updated_at`

`program_name`은 `public.school_programs.school_name`을 복제한 표시용 컬럼이다.
canonical 키는 여전히 `program_id` 하나만 사용한다.
이 컬럼은 수동 입력값이 아니라 DB에서 자동 동기화되는 denormalized display cache로 취급한다.

1. 지원 일정
- `application_open`
- `application_open_note`
- `final_deadline`
- `final_deadline_note`
- `closure_effective_date`
- `interview_start_date`
- `interview_end_date`
- `interview_note`
- `cohort_start_date`
- `cohort_start_term`
- `cohort_start_note`

2. 입학요건
- `gpa_min`
- `science_gpa_min`
- `has_prerequisite_coursework`
- `prerequisite_policy_note`
- `english_requirement`
- `gre_requirement`
- `gre_min_total`
- `gre_min_verbal`
- `gre_min_quantitative`
- `gre_min_writing`
- `gre_valid_within_years`
- `gre_requirement_note`
- `icu_years_min`
- `icu_requirement_note`
- `shadowing_requirement`
- `shadowing_hours`
- `shadowing_note`
- `recommendation_count`
- `recommendation_note`
- `interview_note`
- `rn_license_note`
- `essay_note`
- `resume_cv_note`

3. 운영/성과
- `credits`
- `duration_months`
- `class_size_min`
- `class_size_max`
- `attrition_rate`
- `employment_rate`
- `nce_first_time_pass_rate`

URL inventory는 `site_data_programs`에 컬럼으로 두지 않는다.
대표 URL과 seed/discovered URL, crawl 상태는 `site_data_pages_current`가 `page_type`, `is_seed`, `discovery_method`, `fetch_status`, `fetch_method`, `http_status`, `crawl_note`로 관리한다.

## 4. site_detail_prerequisites / site_detail_prerequisites_v2

선수과목은 wide column보다 row 구조가 맞다.
다만 기존 `site_detail_prerequisites`는 flat row라 `AND / OR / combined / sequence`를 정확히 표현하지 못하므로, 재수집은 `site_detail_prerequisites_v2`를 기준으로 진행한다.
기존 `site_detail_prerequisites`는 cutover 전까지 legacy로 유지한다.

legacy 기본 컬럼:
- `program_id`
- `page_current_id`
- `subject_key`
- `requirement_level`
- `min_credits`
- `min_grade`
- `lab_required`
- `recency_note`
- `equivalency_note`
- `note`
- `evidence_snippet`
- `source_url`

legacy 대표 `subject_key`:
- `statistics`
- `chemistry_general`
- `chemistry_organic`
- `chemistry_flexible`
- `chemistry_physics`
- `biochemistry`
- `biology`
- `anatomy_physiology`
- `microbiology`
- `pathophysiology`
- `pharmacology`
- `physics`
- `health_assessment`
- `research`
- `writing`
- `social_science`
- `upper_level_science_math`
- `other`

정책 레벨 규칙:

- `has_prerequisite_coursework=true`: 학교가 prerequisite coursework framework를 공개한 경우. `required`뿐 아니라 `recommended` course preparation만 공개한 경우도 포함한다.
- `has_prerequisite_coursework=false`: 학교가 `no prerequisite courses`, `no specific course or major required`처럼 course-level prerequisite가 없다고 명시한 경우.
- `has_prerequisite_coursework=NULL`: 현재 공식 source로는 course prerequisite 유무를 확정할 수 없는 경우.
- `prerequisite_policy_note`: 위 정책 문구와 예외를 저장한다. 예를 들어 `no specific prerequisite coursework is required, but chemistry and physics preparation is recommended` 같은 문구는 여기 둔다.

v2 핵심 추가 컬럼:

- `rule_no`
- `branch_no`
- `row_no`
- `subject_form`
- `display_label`
- `tooltip_note`

v2 규칙:

- 서로 다른 `rule_no`는 누적 `AND`
- 같은 `rule_no` 안 다른 `branch_no`는 `OR`
- 같은 `rule_no + branch_no` 안 여러 row는 누적 `AND`
- `subject_key`는 원자 과목일 때만 사용
- `combined_course`, `combined_sequence`, `broad_requirement`는 `subject_key=NULL`을 기본으로 한다
- v2 canonical chemistry key는 `general_chemistry`, `inorganic_chemistry`, `organic_chemistry`, `biochemistry`
- broad requirement는 `display_label + tooltip_note`로 표현

## 5. site_detail_english_scores

영어 점수는 별도 row 테이블로 유지한다.
한 학교가 여러 시험 기준을 동시에 가질 수 있고, section minimum도 함께 가질 수 있기 때문이다.

기본 컬럼:
- `program_id`
- `page_current_id`
- `exam_key`
- `stage`
- `applies_to`
- `overall_score_text`
- `overall_score_numeric`
- `speaking_score_text`
- `speaking_score_numeric`
- `writing_score_text`
- `writing_score_numeric`
- `reading_score_text`
- `reading_score_numeric`
- `listening_score_text`
- `listening_score_numeric`
- `note`
- `waiver_note`
- `evidence_snippet`
- `source_url`

대표 `exam_key`:
- `toefl_ibt`
- `ielts`
- `duolingo`
- `pte`
- `other`

## 6. site_detail_certifications

자격증은 항목 종류가 고정적이지만 같은 구조의 반복 row이므로 메인 테이블 컬럼으로 펴지 않는다.

기본 컬럼:
- `program_id`
- `page_current_id`
- `cert_key`
- `requirement_level`
- `stage_raw`
- `note`
- `evidence_snippet`
- `source_url`

대표 `cert_key`:
- `bls`
- `acls`
- `pals`
- `ccrn`
- `other`

## 7. site_detail_cost_items

비용은 학교별로 resident/non-resident, cadence, delivery mode, location scope가 달라질 수 있으므로 별도 row 구조로 저장한다.

기본 컬럼:
- `program_id`
- `page_current_id`
- `item_key`
- `amount_text`
- `amount_numeric`
- `currency`
- `cadence`
- `residency_scope`
- `delivery_scope`
- `location_scope`
- `track_scope`
- `applies_to`
- `effective_period_text`
- `note`
- `evidence_snippet`
- `source_url`

## 7. 페이지 수집

학교 사이트 정보는 한 페이지에 몰려 있을 수도 있고 여러 페이지로 흩어져 있을 수도 있다.
그래서 페이지 단위 원문을 유지한다.

`site_data_pages_current`
- 같은 프로그램 아래 관련 URL 최신본
- `main_program`, `admissions`, `apply`, `tuition`, `curriculum`, `faq`, `outcomes`, `clinical`, `faculty`, `other`
- seed URL과 discovery URL을 모두 포함
- `fetch_method`, `crawl_note`, `page_meta_json`에 crawl 메타를 보존
- PDF source는 현재 서버 파일시스템에도 복제 저장하고 `source_file_url`, `source_file_path`, `source_file_sha256`로 즉시 열 수 있게 한다.

`site_data_page_snapshots`
- raw HTML과 normalized text 이력
- hash 기반 재검토 기준
- PDF snapshot도 동일한 로컬 파일 링크를 가진다.

## 8. 수집 방식

초기 단계는 수동 중심이다.

1. School Search `Website`를 seed URL로 저장
2. 학교 홈페이지와 검색엔진을 사용해 admissions/tuition/curriculum/faq/outcomes 관련 URL을 추가 확보
3. 페이지 HTML/text를 저장
   - PDF는 raw body를 그대로 현재 서버에 저장하고 DB row에 로컬 링크를 남긴다.
4. 사람이 페이지를 읽고 `site_data_programs`, `site_detail_certifications`, `site_detail_prerequisites`, `site_detail_english_scores`, `site_detail_cost_items`에 최종 입력
5. 페이지 hash가 바뀌면 해당 학교만 다시 검토

검색엔진 보조 수집 원칙:
- 같은 학교 공식 도메인만 사용
- 최대 depth `10`
- 필요 페이지를 찾는 것이 목적이며, 완전 자동화가 목적이 아니다

## 9. 자동 분석의 역할

자동 분석은 `최종 저장`이 아니라 `보조 분석`만 담당한다.

허용 역할:
- 관련 페이지 후보 찾기
- admissions / tuition / faq / outcomes 페이지 분류
- 영어 점수, ICU, 자격증, deadline 후보 문장 찾기
- 재검토가 필요한 페이지 표시

금지 역할:
- 분석 결과를 곧바로 학생-facing 최종 데이터로 저장

## 10. 앞으로의 확장

현재는 `site_data_programs`가 넓은 테이블이어도 괜찮다.
컬럼이 실제로 과도하게 불어나고 유지비가 커질 때만 카테고리별 분리를 다시 검토한다.

지금은 다음 우선순위를 지킨다.
- 정확한 수동 초기 데이터셋 구축
- 페이지 원문/이력 보존
- 학교별 규칙 축적
- 이후에만 자동화 범위 확대
