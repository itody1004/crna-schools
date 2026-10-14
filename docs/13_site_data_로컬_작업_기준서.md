# site_data 로컬 작업 기준서

## 1. 목적

이 문서는 `site_data` 수집/정리 작업을 할 때 **DB 전체 스키마를 매번 다시 조회하지 않도록** 만드는 로컬 기준서다.

이 문서만 보고 아래를 바로 판단할 수 있어야 한다.

- 어떤 테이블에 무엇을 저장하는지
- 어떤 컬럼이 최종 정제본인지
- 어떤 컬럼이 raw source인지
- 어떤 값 형식으로 넣어야 하는지
- 어떤 상태를 어디에 기록해야 하는지
- 중복 입력과 중복 재조회는 어떻게 막는지

핵심 원칙:

- `school_search_*`, `coa_*`, `site_data_*`는 서로 섞지 않는다.
- `site_data` 최종값은 학교 공식 웹사이트만 근거로 쓴다.
- `school_search`, `COA`, 제3자 요약 페이지는 `site_data_programs`와 `site_detail_*`를 보강하는 용도로 쓰지 않는다.
- 세 축은 모두 `public.school_programs.id`로만 연결한다.
- `site_data_programs`와 `site_detail_*`는 **최종 정제본**이다.
- raw HTML/원문 텍스트는 `site_data_pages_current`, `site_data_page_snapshots`에만 둔다.
- 학교 단위로 처리한다.
- 한 번에 많은 학교를 열지 않는다.
- 기존 최종값은 함부로 덮지 않는다.
- 명백한 오기입/비정규화/임시값만 수정한다.

## 2. 학교 단위 작업 순서

학교 1개는 아래 순서로 끝까지 처리한다.

1. `school_programs`에서 대상 프로그램 확인
2. `site_data_programs` 기존 row 확인
3. `site_data_pages_current` 기존 URL/상태 확인
4. 필요한 공식 페이지를 `site_data_pages_current`에 등록
5. 페이지 fetch 후 `site_data_page_snapshots`에 raw/html/text 저장
6. 페이지를 읽고 사람이 `site_data_programs`, `site_detail_*`에 최종값 입력
7. 접속 불가/브라우저 필요/추후 재방문 필요는 `site_followup_status`와 page row 상태에 기록

학교 1개가 끝나면 그 학교 작업을 닫고 다음 학교로 넘어간다.

## 3. active 테이블 목록

현재 `site_data` 작업에 직접 관련된 active 테이블은 아래 7개다.

### 3.1 상위 테이블

- `public.site_data_programs`
- `public.site_data_pages_current`
- `public.site_data_page_snapshots`

### 3.2 하위 detail 테이블

- `public.site_detail_certifications`
- `public.site_detail_english_scores`
- `public.site_detail_prerequisites`
- `public.site_detail_cost_items`

### 3.3 연결 기준

- 모든 `site_data` row는 `program_id -> public.school_programs.id`로 연결한다.
- `page_current_id`는 선택적 provenance 용도다.
- detail row는 `program_id`가 필수이고, `page_current_id`는 있으면 넣는다.

## 4. 테이블별 역할과 쓰기 규칙

### 4.1 `public.school_programs`

역할:

- 전체 시스템의 canonical 프로그램 축
- `school_search`, `coa`, `site_data`를 연결하는 유일한 기준키

핵심 컬럼:

| 컬럼 | 타입 | 규칙 |
|---|---|---|
| `id` | `uuid` | 모든 source 연결 기준 |
| `state` | `text` | 필수 |
| `location` | `text` | 필수 |
| `school_name` | `text` | 필수 |
| `slug` | `text` | 필수, unique |
| `latitude`, `longitude` | `numeric` | 지오코드 |
| `crna_lifecycle_status` | `text` | `active`, `inactive`, `closing_announced` |
| `status_reason` | `text` | lifecycle 보조 설명 |

쓰기 규칙:

- `site_data` 작업 중에는 보통 수정하지 않는다.
- 단, 학교 식별 자체가 틀린 경우만 별도 정리 작업으로 수정한다.

### 4.2 `public.school_search_current`

역할:

- School Search 최신 raw/current source
- 카탈로그 기본 구조 source

핵심 컬럼:

| 컬럼 | 타입 | 규칙 |
|---|---|---|
| `program_id` | `uuid` | `school_programs.id`에 unique 연결 |
| `school_search_id` | `text` | School Search 외부 식별자, unique |
| `detail_url` | `text` | 상세 source URL |
| `payload_json` | `jsonb` | 현재 상세 원문 구조화 데이터 |
| `payload_hash` | `text` | current 동일성 판단 |
| `fetched_at` | `timestamptz` | 최신 fetch 시각 |

쓰기 규칙:

- `site_data` 작업에서 수정하지 않는다.
- `site_data`의 seed URL 확보용 참고 source다.

### 4.3 `public.school_search_snapshots`

역할:

- School Search 이력

쓰기 규칙:

- `site_data` 작업에서 수정하지 않는다.

### 4.4 `public.coa_current`

역할:

- COA accreditation current source

핵심 컬럼:

| 컬럼 | 타입 | 규칙 |
|---|---|---|
| `program_id` | `uuid` | 매칭되면 연결 |
| `coa_program_name_raw` | `text` | 원문 프로그램명 |
| `decision_pdf_url` | `text` | COA 근거 PDF |
| `payload_json` | `jsonb` | DLR/NRD/decision 등 |
| `match_method` | `text` | `bootstrap`, `auto_exact`, `auto_fuzzy`, `manual` |
| `confidence` | `numeric` | 매칭 confidence |
| `manual_locked` | `boolean` | 수동 고정 여부 |

쓰기 규칙:

- `site_data` 작업에서 수정하지 않는다.
- accreditation 관련 참고 source로만 본다.

### 4.5 `public.coa_snapshots`

역할:

- COA 이력

쓰기 규칙:

- `site_data` 작업에서 수정하지 않는다.

### 4.6 `public.program_aliases`

역할:

- 학교/프로그램 이름 차이 대응

핵심 컬럼:

| 컬럼 | 타입 | 규칙 |
|---|---|---|
| `program_id` | `uuid` | 연결 대상 |
| `source_system` | `text` | `school_search`, `coa`, `manual`, `site_data` |
| `alias_raw` | `text` | 원문 별칭 |
| `alias_norm` | `text` | 정규화 별칭 |
| `alias_type` | `text` | `official`, `historical`, `manual`, `brand_rename` |

쓰기 규칙:

- 이름 충돌/과거 명칭 대응에만 쓴다.
- `site_data` 수동 입력 중 새로운 공식 명칭이 필요할 때만 추가한다.

### 4.7 `public.match_review_queue`

역할:

- `school_search`/`coa` 매칭 검토 큐

쓰기 규칙:

- `site_data` 수동 입력과 직접 섞지 않는다.
- 이름 문제로 `program_id`가 불확실할 때만 참고한다.

## 5. `site_data_programs`

역할:

- 학교 홈페이지 기준 수동 확정 메인 테이블
- 프로그램당 최대 1 row
- raw source가 아니라 **최종 정제본**

### 5.1 생성 규칙

- row는 **실제로 입력할 데이터가 있을 때만** 만든다.
- placeholder row를 미리 만들지 않는다.
- `program_id`가 PK다.
- `program_name`은 `public.school_programs.school_name`에서 자동 동기화되는 표시용 컬럼이다.
- `program_name`을 기준키처럼 쓰지 않는다. canonical 키는 항상 `program_id`다.

### 5.2 follow-up 상태

| 값 | 의미 | 사용 시점 |
|---|---|---|
| `ready` | 추가 후속 작업 없음 | 충분히 채워졌거나 현재 상태로 종료 가능 |
| `needs_browser` | 단순 HTTP fetch로 안 되고 브라우저 필요 | 403, JS 렌더링 등 |
| `parse_failed` | 페이지는 확보했지만 해석 실패 | raw는 있으나 정리 실패 |
| `json_only` | 구조적/메타 정보만 있고 최종 입력 미완 | 임시 상태 |
| `needs_followup` | 추후 재방문이 필요한 상태 | 페이지/정보 부족 |

원칙:

- `site_followup_status`는 **프로그램 단위 요약 상태만** 저장한다.
- 상세 fetch 실패/403/ignored는 `site_data_pages_current`에 남긴다.

### 5.3 일정 컬럼

| 컬럼 | 타입 | 의미 | 입력 규칙 |
|---|---|---|---|
| `application_open` | `date` | 접수 시작일 | cycle 기준 구체 날짜 |
| `application_open_note` | `text` | 시작 관련 문맥 | 날짜만으로 의미가 안 남을 때 |
| `final_deadline` | `date` | 최종 마감일 | cycle 기준 구체 날짜 |
| `final_deadline_note` | `text` | 최종 마감 문맥 | 예: full consideration |
| `interview_start_date` | `date` | 인터뷰 시작일 | 정확한 날짜 있을 때 |
| `interview_end_date` | `date` | 인터뷰 종료일 | 범위/복수일정 중 마지막 날짜 |
| `interview_note` | `text` | 인터뷰 설명 | 날짜로 못 담는 형식/조건 |
| `cohort_start_date` | `date` | 정확한 코호트 시작일 | 정확한 날짜 있을 때 |
| `cohort_start_term` | `text` | 시작 학기/텀 | `Spring`, `Summer`, `Fall`, `Winter` |
| `cohort_start_note` | `text` | 시작 관련 설명 | 예: `typically May` |

입력 규칙:

- 정확한 날짜면 그대로 `date`
- 매년 반복 월/일이면 해당 cycle의 구체 `date`로 정규화
- 원래 recurring 정보는 `*_note`에 남긴다
- 보충 문맥은 `*_note`
- `voluntarily closing effective August 31, 2026` 같은 문구는 `final_deadline`이 아니라 `closure_effective_date`다
- exact date는 없지만 공식 source가 분명히 rolling이 아닌 seasonal/fixed-cycle admissions를 보여주면 note 앞에 `Fixed-cycle admissions.`를 넣는다

### 5.4 requirement 컬럼

| 컬럼 | 타입 | 의미 | 입력 규칙 |
|---|---|---|---|
| `gpa_min` | `numeric(4,2)` | 최소 GPA | 숫자만 |
| `science_gpa_min` | `numeric(4,2)` | 최소 science GPA | 숫자만 |
| `has_prerequisite_coursework` | `boolean` | prerequisite coursework framework 존재 여부 | `true`: required/recommended coursework가 공개됨, `false`: 공식적으로 no prerequisite coursework, `NULL`: 미확정 |
| `prerequisite_policy_note` | `text` | prerequisite coursework 정책 설명 | `no prerequisite courses`, `no specific course or major required`, 예외/보완 문구 |
| `english_requirement` | `text` | 영어 시험 요구 강도 | `required`, `preferred`, `conditional`, `not_required`, `unknown` |
| `gre_requirement` | `text` | GRE 강도 | `required`, `preferred`, `conditional`, `not_required`, `unknown` |
| `gre_min_total` | `numeric(6,2)` | GRE 총점 최소 | 있을 때만 |
| `gre_min_verbal` | `numeric(6,2)` | GRE verbal 최소 | 있을 때만 |
| `gre_min_quantitative` | `numeric(6,2)` | GRE quantitative 최소 | 있을 때만 |
| `gre_min_writing` | `numeric(4,2)` | GRE writing 최소 | 있을 때만 |
| `gre_valid_within_years` | `smallint` | GRE 유효 연수 | 있을 때만 |
| `gre_requirement_note` | `text` | GRE 규칙 보충 설명 | 조건/예외/면제/최소점수 미공개 여부. `gre_requirement`가 있으면 note도 채움 |
| `icu_years_min` | `numeric(4,2)` | ICU 최소 연수 | 숫자만 |
| `icu_requirement_note` | `text` | ICU 세부 조건 설명 | 허용/불가 unit, 시점 조건, full-time 여부 |
| `shadowing_requirement` | `text` | shadowing 강도 | `required`, `preferred`, `conditional`, `unknown` |
| `shadowing_hours` | `numeric(6,2)` | shadowing 시간 | 숫자만 |
| `shadowing_note` | `text` | shadowing 보충 설명 | CRNA shadowing, interview stage 등 |
| `recommendation_count` | `smallint` | 추천서 개수 | 숫자만 |
| `recommendation_note` | `text` | 추천인 유형/조건 설명 | 예: supervisor 1 + CRNA/physician 1 |
| `rn_license_note` | `text` | RN 면허 설명 | 주/시점/무결점 조건 |
| `essay_note` | `text` | 에세이 설명 | 형식/분량/주제 |
| `resume_cv_note` | `text` | resume/CV 설명 | 요구 내용/형식 |

입력 규칙:

- 숫자만 확실한 값은 numeric만 넣는다.
- 구조 문자열(`required | application | ...`) 금지.
- 사람이 읽는 최종 note만 넣는다.

### 5.5 운영/성과 컬럼

| 컬럼 | 타입 | 의미 | 입력 규칙 |
|---|---|---|---|
| `credits` | `numeric(6,2)` | 총 학점 | 숫자 |
| `duration_months` | `smallint` | 기간(개월) | 숫자 |
| `cost_structure` | `text` | 비용 공개 구조 | `total_program`, `rate_only` |
| `total_cost` | `numeric(12,2)` | 공식 전체 프로그램 총액 | 학교 공식 웹사이트가 직접 공개할 때만 |
| `total_cost_note` | `text` | total cost 보정 설명 | 왜 total을 썼는지 / 왜 숨겼는지 |
| `class_size_min` | `smallint` | 클래스 규모 하한 | 범위면 하한 |
| `class_size_max` | `smallint` | 클래스 규모 상한 | 범위면 상한 |
| `attrition_rate` | `numeric(5,2)` | attrition % | 숫자 |
| `employment_rate` | `numeric(5,2)` | 취업률 % | 숫자 |
| `nce_first_time_pass_rate` | `numeric(5,2)` | NCE 첫 응시 합격률 % | 숫자 |

### 5.6 금지 규칙

- raw HTML/원문 문장 그대로 붙여넣지 않는다.
- `required | application | ... | URL` 같은 구조 문자열 금지.
- URL inventory를 `site_data_programs` 컬럼으로 두지 않는다.
- placeholder row 생성 금지.

## 6. `site_data_pages_current`

역할:

- 학교 사이트 관련 URL의 최신 canonical row
- seed/discovered URL inventory + fetch 상태 + 최신 텍스트
- PDF source의 현재 서버 로컬 파일 링크

### 6.1 주요 컬럼

| 컬럼 | 타입 | 의미 | 규칙 |
|---|---|---|---|
| `id` | `uuid` | page row id | PK |
| `program_id` | `uuid` | 연결 대상 프로그램 | 필수 |
| `page_url` | `text` | canonical URL | `(program_id, page_url)` unique |
| `page_type` | `text` | 페이지 타입 | 아래 enum 사용 |
| `is_seed` | `boolean` | seed URL 여부 | 첫 진입 URL 표시 |
| `discovered_from_page_id` | `uuid` | 어떤 페이지에서 발견됐는지 | 있으면 저장 |
| `discovery_method` | `text` | URL 발견 방식 | `seed`, `search_manual` 등 |
| `is_active` | `boolean` | 현재 유효 URL 여부 | deprecated 페이지는 false 가능 |
| `fetch_status` | `text` | fetch 상태 | `queued`, `fetched`, `failed`, `ignored` |
| `title` | `text` | 페이지 title | 있으면 저장 |
| `http_status` | `integer` | 최근 HTTP 상태코드 | 예: `200`, `403` |
| `content_type` | `text` | 응답 content-type | HTML/PDF 등 |
| `fetch_method` | `text` | 실제 fetch 방식 | 아래 enum 사용 |
| `crawl_note` | `text` | page 단위 보조 설명 | 실패/차단/수동 메모 |
| `html_hash` | `text` | 현재 HTML hash | 변경 감지용 |
| `text_hash` | `text` | 현재 normalized text hash | 재분석 기준 |
| `source_file_path` | `text` | 현재 서버 로컬 파일 상대경로 | PDF 등 원본 파일 저장 위치 |
| `source_file_url` | `text` | 현재 서버에서 바로 열 수 있는 링크 | `/assets/site-source-files/...` |
| `source_file_sha256` | `text` | 저장 파일 sha256 | dedupe / 무결성 확인 |
| `raw_html` | `text` | 현재 최신 raw HTML | raw source |
| `normalized_text` | `text` | 정제 텍스트 | 추출/검토용 |
| `page_meta_json` | `jsonb` | 페이지 메타 | 수동 추가 메모/host 등 |
| `fetched_at` | `timestamptz` | 마지막 fetch 시각 | 최신성 판단 |
| `created_at`, `updated_at` | `timestamptz` | 생성/수정 시각 | 트리거 갱신 |

### 6.2 page_type enum

허용값:

- `main_program`
- `admissions`
- `apply`
- `tuition`
- `curriculum`
- `faq`
- `outcomes`
- `clinical`
- `faculty`
- `other`

### 6.3 fetch_method enum

허용값:

- `http_simple`
- `http_headers`
- `browser`
- `manual`

### 6.4 fetch_status enum

허용값:

- `queued`
- `fetched`
- `failed`
- `ignored`

### 6.5 쓰기 규칙

- 같은 `program_id + page_url`는 중복 row 생성 금지
- URL은 normalize 후 저장
- `site_followup_status`보다 상세한 실패 사유는 여기 남긴다.
- 같은 URL 재조회가 필요 없는 경우 `crawl_note`에 이유를 남기고 `ignored`로 둘 수 있다.
- `content_type`이 PDF면 현재 서버 파일시스템에도 저장하고 `source_file_*`를 채운다.

## 7. `site_data_page_snapshots`

역할:

- 페이지 raw/html/text 이력
- 변화 감지와 재검토용

주요 컬럼:

| 컬럼 | 타입 | 의미 |
|---|---|---|
| `page_current_id` | `uuid` | 현재 페이지 row 연결 |
| `page_url` | `text` | 스냅샷 시점 URL |
| `http_status` | `integer` | 스냅샷 시점 상태코드 |
| `fetch_method` | `text` | 스냅샷 시점 fetch 방식 |
| `crawl_note` | `text` | 스냅샷 시점 메모 |
| `html_hash` | `text` | HTML hash |
| `text_hash` | `text` | text hash |
| `source_file_path` | `text` | 현재 서버 로컬 파일 상대경로 |
| `source_file_url` | `text` | 현재 서버에서 바로 여는 링크 |
| `source_file_sha256` | `text` | 저장 파일 sha256 |
| `raw_html` | `text` | 원문 HTML |
| `normalized_text` | `text` | 정제 텍스트 |
| `page_meta_json` | `jsonb` | 보조 메타 |
| `fetched_at` | `timestamptz` | 실제 수집 시각 |

쓰기 규칙:

- 같은 `(page_current_id, html_hash, text_hash)`는 중복 저장 안 함
- raw/html/text 이력이므로 최종 정제값을 여기 수정하지 않는다.
- PDF snapshot은 current row와 같은 로컬 파일을 재사용할 수 있다.

## 8. `site_detail_english_scores`

역할:

- 영어 시험 기준 row
- 학교 하나에 여러 시험 row 가능

주요 컬럼:

| 컬럼 | 타입 | 의미 |
|---|---|---|
| `program_id` | `uuid` | 연결 프로그램 |
| `page_current_id` | `uuid` | 출처 페이지 |
| `exam_key` | `text` | 시험 종류 |
| `stage` | `text` | 적용 시점 |
| `applies_to` | `text` | 적용 대상 |
| `overall_score_text` | `text` | 텍스트 점수 표현 |
| `overall_score_numeric` | `numeric` | 숫자 점수 |
| `speaking_score_text`, `speaking_score_numeric` | | speaking 점수 |
| `writing_score_text`, `writing_score_numeric` | | writing 점수 |
| `reading_score_text`, `reading_score_numeric` | | reading 점수 |
| `listening_score_text`, `listening_score_numeric` | | listening 점수 |
| `note` | `text` | 보충 설명 |
| `waiver_note` | `text` | waiver/면제 설명 |
| `evidence_snippet` | `text` | 근거 문장 |
| `source_url` | `text` | 출처 URL |

### 8.1 stage enum

허용값:

- `application`
- `interview`
- `admission`
- `matriculation`
- `program_start`
- `ongoing`
- `unknown`

쓰기 규칙:

- 시험마다 row 하나씩
- 점수 불일치 시 text/numeric을 둘 다 맞춰서 수정
- 시험명 예시는 `toefl_ibt`, `toefl_cbt`, `ielts`, `duolingo`, `pte`, `other`

## 9. `site_detail_certifications`

역할:

- BLS/ACLS/PALS/CCRN 등 인증 요건 row

주요 컬럼:

| 컬럼 | 타입 | 의미 |
|---|---|---|
| `program_id` | `uuid` | 연결 프로그램 |
| `page_current_id` | `uuid` | 출처 페이지 |
| `cert_key` | `text` | `bls`, `acls`, `pals`, `ccrn`, `other` |
| `requirement_level` | `text` | `required`, `preferred`, `conditional`, `unknown` |
| `stage_raw` | `text` | application/interview/matriculation 등 원문 stage |
| `note` | `text` | 설명 |
| `evidence_snippet` | `text` | 근거 문장 |
| `source_url` | `text` | 출처 URL |

쓰기 규칙:

- 인증 1종당 row 1개
- 같은 `program_id + cert_key + stage_raw + source_url`는 중복 저장 금지
- 정형화가 어려운 stage는 `stage_raw`에 최종 정제 텍스트로 넣는다.

## 10. `site_detail_prerequisites` / `site_detail_prerequisites_v2`

역할:

- `site_detail_prerequisites`: legacy prerequisite row
- `site_detail_prerequisites_v2`: `AND / OR / combined / broad requirement`를 구조화한 새 prerequisite row

주요 컬럼:

| 컬럼 | 타입 | 의미 |
|---|---|---|
| `program_id` | `uuid` | 연결 프로그램 |
| `page_current_id` | `uuid` | 출처 페이지 |
| `subject_key` | `text` | 과목 식별자 |
| `requirement_level` | `text` | `required`, `recommended`, `optional`, `not_required`, `unknown` |
| `min_credits` | `numeric` | 최소 학점 |
| `min_grade` | `text` | 최소 성적 |
| `lab_required` | `boolean` | lab 필요 여부 |
| `recency_note` | `text` | 최근성 조건 |
| `equivalency_note` | `text` | 동등 과목 조건 |
| `note` | `text` | 보충 설명 |
| `evidence_snippet` | `text` | 근거 문장 |
| `source_url` | `text` | 출처 URL |

subject_key 예시:

- `statistics`
- `chemistry_general`
- `chemistry_organic`
- `chemistry_flexible`
- `chemistry_physics`
- `biochemistry`
- `biology`
- `anatomy`
- `physiology`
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

legacy 쓰기 규칙:

- `anatomy`와 `physiology`가 분리돼 있으면 분리해서 입력
- truly combined일 때만 `anatomy_physiology`
- `no prerequisite coursework` 같은 정책성 값은 `site_detail_prerequisites`에 넣지 않고 `site_data_programs.has_prerequisite_coursework` / `prerequisite_policy_note`에 둔다
- `recommended chemistry/physics preparation`처럼 실제 과목군이 공개되면 `has_prerequisite_coursework=true`를 유지하고, 정책 예외는 `prerequisite_policy_note`에 적는다

v2 추가 규칙:

- `rule_no`: 누적 prerequisite rule block
- `branch_no`: 같은 rule 안의 대안 그룹(`OR`)
- `row_no`: 같은 branch 안의 순서
- `subject_form`: `atomic_course`, `combined_course`, `combined_sequence`, `broad_requirement`
- `combined_course`, `combined_sequence`, `broad_requirement`는 `subject_key=NULL`을 기본으로 한다
- chemistry canonical key는 `general_chemistry`, `inorganic_chemistry`, `organic_chemistry`, `biochemistry`
- `display_label`: UI 기본 라벨
- `tooltip_note`: broad requirement, `A&P I/II`, `or equivalent` 같은 설명
- 재수집은 v2만 입력하고, legacy는 cutover 전까지 읽기 호환용으로 유지한다

## 11. `site_detail_cost_items`

역할:

- resident/non-resident, cadence, delivery/track별 비용 row

주요 컬럼:

| 컬럼 | 타입 | 의미 |
|---|---|---|
| `program_id` | `uuid` | 연결 프로그램 |
| `page_current_id` | `uuid` | 출처 페이지 |
| `item_key` | `text` | 비용 항목 종류 |
| `amount_text` | `text` | 원표현 |
| `amount_numeric` | `numeric` | 숫자 금액 |
| `currency` | `text` | 통화 |
| `cadence` | `text` | `per_credit`, `per_term`, `per_semester`, `per_year`, `total_program`, `one_time` 등 |
| `residency_scope` | `text` | `resident`, `non_resident`, `all` 등 |
| `delivery_scope` | `text` | `on_campus`, `online`, `technology_delivered`, `all` 등 |
| `location_scope` | `text` | 지역 조건 |
| `track_scope` | `text` | 프로그램 트랙 조건 |
| `applies_to` | `text` | 추가 적용 대상 |
| `effective_period_text` | `text` | 유효 시기 설명 |
| `note` | `text` | 보충 설명 |
| `evidence_snippet` | `text` | 근거 문장 |
| `source_url` | `text` | 출처 URL |

쓰기 규칙:

- 비용 row는 self-contained 해야 한다.
- 한 row의 note/evidence에 다른 비용 2~3개를 같이 넣지 않는다.
- 실제 세부 페이지 URL을 `source_url`로 둔다.
- 화면 `total_cost_usd`를 보정해야 하면 `site_data_programs.cost_structure`, `site_data_programs.total_cost`, `site_data_programs.total_cost_note`를 함께 쓴다.
- `cost_structure='total_program'`이면 `total_cost`는 학교 공식 웹사이트가 직접 공개한 전체 프로그램 총액만 넣는다.
- `cost_structure='rate_only'`이면 학교 공식 웹사이트가 `per_credit`, `per_term`, `per_semester`, `per_year`만 공개한 상태이므로 화면 `total_cost_usd`는 비운다.

## 12. 중복 방지 키와 update 규칙

### 12.1 프로그램 단위

- `site_data_programs.program_id`
  - 한 프로그램당 최대 1 row

### 12.2 페이지 단위

- `site_data_pages_current`
  - unique `(program_id, page_url)`
- `site_data_page_snapshots`
  - unique `(page_current_id, html_hash, text_hash)`

### 12.3 detail 단위

- 영어:
  - unique `(program_id, exam_key, applies_to, source_url)` with `NULLS NOT DISTINCT`
- 인증:
  - unique `(program_id, cert_key, stage_raw, source_url)` with `NULLS NOT DISTINCT`
- 비용:
  - unique `(program_id, item_key, amount_text, cadence, residency_scope, delivery_scope, location_scope, track_scope, source_url)` with `NULLS NOT DISTINCT`

### 12.4 update 원칙

- raw/current page는 upsert 가능
- final curated data는 수동 검토 후 수정
- 기존값이 비어 있으면 채움
- 기존값이 명백히 잘못됐거나 비정규화된 경우만 수정
- 추론 금지

## 13. 학교 단위 최소 조회 규칙

학교 1개 작업 시 DB 조회는 아래만 한다.

1. `school_programs` 해당 row
2. `site_data_programs` 해당 row
3. `site_data_pages_current` 해당 row들
4. 필요한 detail row 존재 여부

금지:

- 전체 스키마 재조회
- 전체 row count 재조회
- 모든 학교 전체 스캔

## 14. follow-up 상태와 페이지 상태 분리 규칙

### 프로그램 요약 상태

- `site_data_programs.site_followup_status`

이 값은 프로그램 단위 최종 상태다.

예:

- `ready`
- `needs_browser`
- `parse_failed`
- `json_only`
- `needs_followup`

### 페이지 단위 상세 상태

- `site_data_pages_current.fetch_status`
- `site_data_pages_current.http_status`
- `site_data_pages_current.fetch_method`
- `site_data_pages_current.crawl_note`

즉:

- 프로그램 전체 요약은 `site_followup_status`
- 상세 실패 이유는 page row

## 15. 수동 입력 도구 사용 기준

### 15.1 추가 페이지 등록

파일:

- `tools/maintenance/site_data_add_page.py`

역할:

- 수동 검색/조사로 찾은 공식 페이지 URL을 `site_data_pages_current`에 넣는다.

핵심 인자:

- `--program-id`
- `--url`
- `--page-type`
- `--discovery-method`
- `--seed`
- `--note`

의미:

- URL inventory는 이 도구로 추가한다.
- `note`는 `crawl_note`와 `page_meta_json.manual_note`로 들어간다.

### 15.2 최종 데이터 입력

파일:

- `tools/maintenance/site_data_add_verified_item.py`

subcommand:

- `application`
- `requirement`
- `certification`
- `english`
- `prerequisite`
- `cost`
- `outcome`

공통 인자:

- `--program-id`
- `--page-current-id`
- `--source-url`
- `--evidence-snippet`
- `--note`

규칙:

- `application`, `requirement`, `outcome`은 `site_data_programs`에 반영된다.
- `certification`, `english`, `prerequisite`, `cost`는 각 detail 테이블에 row를 만든다.

## 16. 작업 중 자주 나오는 실수

금지 목록:

- `site_data_programs`에 raw HTML/원문 블록 저장
- `site_data_programs`에 URL inventory 컬럼 추가
- detail row에 출처 URL 없이 입력
- 한 note에 여러 인증/비용 row를 줄바꿈으로 몰아넣기
- 같은 URL을 normalize 없이 중복 저장
- `site_followup_status`에 상세 HTTP 실패 사유까지 과하게 적기
- `school_search`, `coa` 값을 `site_data` 최종값처럼 덮어쓰기

## 17. 작업 종료 기준

학교 1개는 아래 둘 중 하나면 닫는다.

### 완료 A

- `site_data_programs` 핵심 필드가 실질적으로 채워짐
- 필요한 detail row가 입력됨
- 관련 공식 페이지가 `site_data_pages_current`에 확보됨

### 완료 B

- 접근 불가/브라우저 필요/구조상 수집 불가가 명확
- `site_followup_status`와 page row 상태에 근거가 남음

## 18. 이 문서를 갱신해야 하는 경우

아래가 바뀌면 이 문서를 같이 수정한다.

- active 테이블 추가/삭제
- enum 허용값 변경
- unique key 변경
- `site_data_programs` 컬럼 추가/삭제/rename
- 수동 입력 도구 인자 변경
- follow-up 상태 규칙 변경
