# site_data 수집 실행 매뉴얼

## 1. 목적

이 문서는 CRNA 학교 공식 홈페이지 데이터를 `site_data_*` 테이블에 넣을 때, 새 세션의 AI가 **같은 순서, 같은 판단 기준, 같은 provenance 규칙**으로 작업하도록 만드는 실행 매뉴얼이다.

이 문서 하나만 읽어도 아래를 그대로 수행할 수 있어야 한다.

- 대상 프로그램 찾기
- 기존 수집 상태 점검
- 공식 source URL 선정
- `site_data_pages_current` / `site_data_page_snapshots` 저장
- `site_data_programs` / `site_detail_*` 최종값 입력
- `page_current_id` / `source_url` provenance 연결
- dead URL, redirect, SSL, 404, 충돌값 처리
- 작업 종료 전 검증

이 문서는 설계 문서가 아니라 **실행 문서**다. 애매하면 이 문서의 실행 규칙을 우선한다.

## 2. 절대 규칙

아래 규칙은 예외 없이 지킨다.

1. 학교는 항상 **1개씩 순차 처리**한다.
2. `site_data_programs`와 `site_detail_*`는 **최종 정제본**이다.
3. `site_data_programs.program_name`은 `school_programs.school_name`을 복제한 표시용 컬럼이며, DB가 자동으로 채운다.
4. 원문 HTML/PDF/text는 반드시 `site_data_pages_current` / `site_data_page_snapshots`에 먼저 저장한다.
5. PDF source는 현재 서버 파일시스템에도 저장하고, `source_file_url`로 바로 열 수 있어야 한다.
6. final row를 넣기 전에, 최소 1개 이상의 공식 source page가 `pages_current`와 `snapshots`에 있어야 한다.
7. detail row는 가능하면 모두 `page_current_id`를 가진다. 이 값이 `NULL`인 상태로 종료하지 않는다.
8. detail row의 `source_url`과 `page_current_id`는 같은 실제 근거 페이지를 가리켜야 한다.
9. `404`, dead guessed URL, redirect landing page, 인증서 오류 페이지를 **증거 source로 사용하지 않는다**.
10. 공식 도메인만 사용한다. 학교 페이지, 학교 카탈로그, 학교 tuition PDF, 학교 admissions FAQ까지만 허용한다.
11. `school_search`, `COA`, 제3자 디렉터리, 랭킹 사이트, 모집 포털 요약 페이지는 `site_data` 최종값 근거로 사용하지 않는다.
12. 공식 사이트에 없는 값은 비워 둔다. `school_search`나 `COA`로 보강하지 않는다.
13. 수집값이 충돌하면 note에 충돌 사실을 남기고, deadline은 더 보수적인 값(보통 더 이른 날짜)을 저장한다.
14. 모르면 비워 두되, 왜 비웠는지는 note 또는 `site_followup_status`로 남긴다.

## 3. 새 세션 시작 루틴

새 채팅에서 이 작업을 이어갈 때는 아래 순서로 시작한다.

### 3.1 현재 프로그램 목록 확인

```sql
select
  p.program_id,
  sp.school_name,
  sp.slug,
  p.site_followup_status,
  p.updated_at
from public.site_data_programs p
join public.school_programs sp on sp.id = p.program_id
order by sp.school_name;
```

### 3.2 provenance 누락 학교 확인

```sql
select
  p.program_id,
  sp.school_name,
  count(distinct pc.id) as pages_current_count,
  count(distinct ps.id) as snapshots_count
from public.site_data_programs p
join public.school_programs sp on sp.id = p.program_id
left join public.site_data_pages_current pc on pc.program_id = p.program_id
left join public.site_data_page_snapshots ps on ps.page_current_id = pc.id
group by p.program_id, sp.school_name
having count(distinct pc.id) = 0
   or count(distinct ps.id) = 0
order by sp.school_name;
```

### 3.3 detail provenance 누락 확인

```sql
select 'prereq' as kind, count(*) as null_count
from public.site_detail_prerequisites
where page_current_id is null
union all
select 'cert', count(*)
from public.site_detail_certifications
where page_current_id is null
union all
select 'english', count(*)
from public.site_detail_english_scores
where page_current_id is null
union all
select 'cost', count(*)
from public.site_detail_cost_items
where page_current_id is null;
```

### 3.4 PDF local-file 누락 확인

```sql
select
  count(*) filter (where content_type ilike '%pdf%') as pdf_rows,
  count(*) filter (where content_type ilike '%pdf%' and source_file_url is null) as pdf_rows_missing_local_file
from public.site_data_pages_current;
```

필요하면 아래 명령으로 한 번에 backfill한다.

```bash
scripts/ops/backfill_site_data_source_files.sh
```

### 3.5 다음 학교 선택 기준

- provenance hole가 있는 학교가 먼저다.
- 그다음 `site_followup_status in ('needs_followup', 'needs_browser', 'parse_failed')` 학교를 우선한다.
- 그 외에는 아직 `site_data_programs` row가 없는 학교 중 공식 source가 잘 보이는 학교부터 처리한다.

## 4. 학교 1개 처리 전체 순서

학교 1개는 아래 9단계를 끝까지 처리하고 닫는다.

### 4.1 프로그램 식별

프로그램을 학교명으로 찾고 `program_id`를 확인한다.

```sql
select id, school_name, slug
from public.school_programs
where school_name ilike '%Maryland%'
order by school_name;
```

### 4.2 기존 상태 점검

반드시 아래를 본다.

- `site_data_programs` existing row
- `site_data_pages_current` existing URL / `fetch_status`
- `site_data_page_snapshots` 유무
- `site_detail_*` existing row

```sql
select *
from public.site_data_programs
where program_id = :program_id;
```

```sql
select
  id,
  page_url,
  page_type,
  is_seed,
  is_active,
  fetch_status,
  http_status,
  content_type,
  source_file_url,
  crawl_note,
  fetched_at
from public.site_data_pages_current
where program_id = :program_id
order by page_url;
```

### 4.3 공식 source URL 선정

학교별로 최소 아래 범주의 공식 페이지를 찾는다.

- `main_program`
- `admissions` 또는 `apply`
- `tuition` 또는 tuition PDF
- 필요 시 `faq`
- 필요 시 `outcomes` / `student achievement`
- 필요 시 `catalog` / curriculum PDF

허용 source:

- 학교 메인 프로그램 페이지
- 학교 admissions 페이지
- 학교 international/english requirement 페이지
- 학교 registrar / student accounts tuition 페이지
- 학교 공식 catalog
- 학교 공식 PDF

금지 source:

- 제3자 블로그
- 포럼
- Reddit
- `allnurses`
- 비공식 mirror
- 다른 학교 summary page

### 4.4 source page를 먼저 등록한다

공식 URL을 찾았으면 final row를 건드리기 전에 먼저 `site_data_pages_current`에 넣는다.

등록 명령:

```bash
scripts/ops/site_data_add_page.sh \
  --program-id "<PROGRAM_ID>" \
  --url "<OFFICIAL_URL>" \
  --seed \
  --discovery-method manual_backfill \
  --note "manual provenance capture YYYY-MM-DD"
```

seed가 아닌 추가 페이지는 `--seed`를 빼고 넣는다.

### 4.5 fetch / snapshot 저장

페이지를 등록한 뒤 바로 fetch해서 `page_snapshots`를 만든다.

```bash
scripts/ops/site_data_pilot.sh \
  --program-id "<PROGRAM_ID>" \
  --max-depth 0 \
  --max-pages-per-program 10
```

원칙:

- provenance backfill이나 수동 수집 때는 `max-depth 0`만 쓴다.
- 새 학교를 광범위하게 크롤링하지 않는다.
- 수집에 실제 사용한 URL만 저장한다.
- PDF가 fetch되면 서버에 로컬 파일도 저장되고 `source_file_*`가 채워져야 한다.

### 4.6 fetch 결과를 확인한다

```sql
select
  page_url,
  fetch_status,
  http_status,
  content_type,
  source_file_url,
  title,
  crawl_note,
  page_meta_json
from public.site_data_pages_current
where program_id = :program_id
order by page_url;
```

판단 규칙:

- `fetch_status='fetched'`: 사용 가능
- `fetch_status='ignored'` + `http_status=404`: dead URL, 근거로 쓰지 않음
- `fetch_status='failed'` + SSL 오류: 공식 live URL이면 SSL 우회 수동 snapshot 고려
- `final_url`이 다른 경우: redirect 목적지와 본문이 실제 프로그램 페이지인지 확인
- `content_type`이 PDF인데 `source_file_url`이 비어 있으면 종료하지 말고 backfill한다.

### 4.7 최종값을 정리해 `site_data_programs`에 넣는다

source를 읽고 사람이 최종값을 넣는다.

`program_name`은 직접 입력하지 않는다.
이 값은 `program_id`를 기준으로 DB trigger가 자동 채운다.

반드시 지키는 순서:

1. schedule
2. GRE / GPA / ICU / prerequisites
3. recommendation / interview / RN / essay / resume
4. credits / duration / class size
5. attrition / employment / NCE first-time pass rate
6. `site_followup_status`

### 4.8 detail row를 넣고 provenance를 연결한다

detail row는 넣은 직후 `page_current_id`를 바로 연결한다.

예시 기준:

- prerequisite: catalog / admissions requirement page
- certification: main program 또는 admissions requirement page
- english: international student / language requirement page
- cost: tuition page 또는 tuition PDF

### 4.9 검증하고 종료한다

학교 1개 종료 전 아래가 모두 만족되어야 한다.

- `pages_current_count > 0`
- `snapshots_count > 0`
- 해당 학교 detail row의 `page_current_id is null`이 `0`
- dead guessed URL을 `source_url` 또는 `page_current_id`로 참조하는 row가 `0`
- conflict가 있으면 note에 남아 있음
- `site_followup_status`가 현재 상태와 맞음

## 5. 컬럼별 수집 규칙

이 섹션은 `site_data_programs` 안에서 실제 어떤 값을 어떻게 저장하는지 정의한다.

### 5.1 일정

| 컬럼 | 입력 규칙 |
|---|---|
| `application_open` | 공식 페이지에 날짜가 있으면 `date`로 저장 |
| `application_open_note` | 오픈일 미공개, recurring 원문, cycle 문맥, conflict를 저장 |
| `final_deadline` | 공식 최종 마감일을 `date`로 저장 |
| `final_deadline_note` | 더 이른 보수적 선택 이유, recurring 원문, full consideration 문구, conflict를 저장 |
| `interview_start_date` / `interview_end_date` | 정확한 날짜 범위일 때만 저장 |
| `interview_note` | invitation-only, month range, committee interview 등 날짜 외 정보 저장 |
| `cohort_start_date` | 정확한 시작일이 있을 때만 저장 |
| `cohort_start_term` | `Spring`, `Summer`, `Fall`, `Winter` |
| `cohort_start_note` | `typically May`, `late May`, `August orientation` 같은 문맥 |

날짜 정규화 규칙:

1. source가 `YYYY-MM-DD`이면 그대로 저장한다.
2. source가 `MM-DD` 또는 `Month Day`로만 나오면 **현재 수집 중인 admissions cycle 연도**를 붙여 `date`로 저장한다.
3. 원래 recurring 값은 반드시 note에 남긴다.
4. 공식 페이지끼리 마감일이 충돌하면 더 이른 날짜를 저장하고 note에 충돌 사실을 적는다.
5. exact date는 없지만 공식 source가 분명히 rolling이 아닌 seasonal/fixed-cycle admissions를 보여주면 note 앞에 `Fixed-cycle admissions.`를 넣어 UI의 `Admission style`이 `dated`로 해석되게 한다.

예시:

- `June 1`만 있으면 `2026-06-01`
- note: `Original recurring month-day source value: 06-01.`

### 5.2 GPA

| 컬럼 | 입력 규칙 |
|---|---|
| `gpa_min` | 학교가 공개한 GPA 기준값을 저장 |
| `science_gpa_min` | strict minimum이 아니어도 학교가 공개한 science GPA 기준값이면 저장 |
| `has_prerequisite_coursework` | 학교가 course-level prerequisite framework를 공개하면 `true`, 공식적으로 없다고 밝히면 `false`, 애매하면 `NULL` |
| `prerequisite_policy_note` | `no prerequisite courses`, `no specific course or major required`, `recommended chemistry/physics preparation` 같은 정책/예외 문구 저장 |
| `english_requirement` | `required`, `preferred`, `conditional`, `not_required`, `unknown` 중 하나 |

운영 규칙:

- 사용자 지시 기준으로 `science_gpa_min`은 엄격한 cutoff만 뜻하지 않는다.
- 학교가 `science GPA 3.25 recommended`처럼 공개한 수치 기준이 있으면 넣는다.
- 값이 전혀 없거나 정성 문구만 있으면 `NULL`

### 5.3 English

| 컬럼 | 입력 규칙 |
|---|---|
| `english_requirement` | `required`, `preferred`, `conditional`, `not_required`, `unknown` 중 하나 |

핵심 규칙:

- TOEFL/IELTS/Duolingo/PTE minimum score가 있으면 보통 `conditional`이다.
- 점수 minimum은 `site_detail_english_scores`에 넣고, 강도 요약만 `site_data_programs.english_requirement`에 넣는다.
- 영어 requirement 언급은 있으나 minimum score가 없으면 `english_requirement`만 채우고 detail row는 비워도 된다.
- 현재 공식 source에서 영어 requirement를 확인하지 못하면 `unknown`이다.

### 5.4 Closure

| 컬럼 | 입력 규칙 |
|---|---|
| `closure_effective_date` | 공식 source가 `voluntarily closing effective ...` 또는 인증 종료일을 명시하면 그 날짜를 저장 |

핵심 규칙:

- `closure_effective_date`는 `application_open`이나 `final_deadline`이 아니다.
- 공식 페이지가 프로그램 종료일만 공개하고 지원 마감일은 공개하지 않으면 `final_deadline`은 비운다.
- closure가 명시된 학교는 보통 `site_followup_status='needs_followup'`로 둔다.

### 5.5 GRE

| 컬럼 | 입력 규칙 |
|---|---|
| `gre_requirement` | `required`, `preferred`, `conditional`, `not_required`, `unknown` 중 하나 |
| `gre_min_total` 등 | 학교가 공개한 수치가 있을 때만 입력 |
| `gre_valid_within_years` | 유효기간이 있을 때만 |
| `gre_requirement_note` | minimum 없음, waiver 없음, preferred benchmark, 해석 근거를 저장. `gre_requirement`를 채우면 note도 같이 채운다. |

핵심 규칙:

- `required`여도 `gre_min_*`는 `NULL`일 수 있다.
- `preferred`인데도 수치 benchmark가 있으면 `gre_min_*`를 넣을 수 있다.
- `gre_requirement`가 `required`, `preferred`, `conditional`, `not_required` 중 하나면 `gre_requirement_note`도 비우지 않는다.
- `unknown`은 종료 상태가 아니다. 반드시 다시 찾는다.
- 공식 문서에 GRE가 요구서류에서 빠져 있고 실질적으로 비요구로 보이면 `not_required`로 정리하고 note에 해석 근거를 남긴다.

### 5.4 ICU

| 컬럼 | 입력 규칙 |
|---|---|
| `icu_years_min` | 숫자 연수 |
| `icu_requirement_note` | 허용 ICU 유형, 불인정 경력, full-time 여부, application 시점/입학 시점, current employment requirement |

예시로 note에 들어갈 수 있는 내용:

- adult/pediatric/level IV neonatal 인정
- ER/PACU/OR/L&D 불인정
- application 시점 기준 1년
- matriculation까지 계속 근무 필요
- U.S. hospital only

### 5.5 추천서 / 인터뷰 / RN / essay / resume

| 컬럼 | 입력 규칙 |
|---|---|
| `recommendation_count` | 숫자만 |
| `recommendation_note` | 추천인 유형과 조합 |
| `rn_license_note` | active, unencumbered, U.S. state, compact 등 |
| `essay_note` | 분량, prompt, video response |
| `resume_cv_note` | CV/resume 요구사항 |

### 5.6 운영 / 성과

| 컬럼 | 의미 | 입력 규칙 |
|---|---|---|
| `credits` | 총 이수 학점 | 공식 curriculum / catalog 기준 |
| `duration_months` | 총 기간 | 개월수 |
| `class_size_min` / `class_size_max` | cohort size 범위 | 있을 때만 |
| `attrition_rate` | 공식 student attrition 비율 | percent numeric |
| `employment_rate` | 공식 employment / job placement 비율 | percent numeric |
| `nce_first_time_pass_rate` | NCE first-time pass rate | percent numeric |

`attrition_rate` 규칙:

- attrition 또는 student attrition으로 공개된 공식 비율만 넣는다.
- acceptance rate, graduation rate와 혼동하지 않는다.
- 공식 페이지가 count만 보여 주고 비율이 없으면 임의 계산하지 않는다.

## 6. detail 테이블 규칙

### 6.1 `site_detail_prerequisites` / `site_detail_prerequisites_v2`

legacy 핵심 컬럼:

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
- `page_current_id`

사용 중인 `subject_key`:

- `statistics`
- `chemistry_general`
- `chemistry_organic`
- `chemistry_organic_or_biochemistry`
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

legacy 규칙:

- 공식 요구가 맞아도 taxonomy에 없으면 억지 매핑하지 않는다.
- taxonomy gap이 있으면 먼저 기록하고, 승인되면 taxonomy를 추가한다.
- `no prerequisite courses`, `no specific course or major required` 같은 정책성 값은 `site_detail_prerequisites`에 넣지 않고 `site_data_programs.has_prerequisite_coursework` / `prerequisite_policy_note`에 둔다.
- 학교가 `required`가 아닌 `recommended` coursework만 공개해도 비교 가능한 course framework면 `has_prerequisite_coursework=true`로 둔다.

v2 규칙:

- 새 prerequisite 입력은 `site_detail_prerequisites_v2` 기준으로 한다.
- 서로 다른 `rule_no`는 누적 `AND`
- 같은 `rule_no` 안 다른 `branch_no`는 `OR`
- 같은 `rule_no + branch_no` 안 여러 row는 누적 `AND`
- `subject_key`는 원자 과목일 때만 사용
- `combined_course`, `combined_sequence`, `broad_requirement`는 `subject_key=NULL`을 기본으로 한다
- chemistry canonical key는 `general_chemistry`, `inorganic_chemistry`, `organic_chemistry`, `biochemistry`
- broad requirement는 `display_label + tooltip_note`로 저장
- `A&P I/II`, `two-course sequence`, `or equivalent` 같은 세부 설명은 `tooltip_note` 또는 `note`에 둔다
- cutover 전까지 legacy prerequisite는 읽기 호환용으로 유지한다

### 6.2 `site_detail_certifications`

사용 중인 `cert_key`:

- `bls`
- `acls`
- `pals`
- `ccrn`
- `other`

규칙:

- application 시 required인지, matriculation 시 required인지 `stage_raw` 또는 `note`에 남긴다.

### 6.3 `site_detail_english_scores`

사용 중인 `exam_key`:

- `toefl_ibt`
- `toefl_cbt`
- `toefl_pbt`
- `ielts`
- `duolingo`
- `pte`
- `other`

규칙:

- 학교가 section minimum까지 공개하면 section 컬럼도 채운다.
- `site_data_programs.english_requirement`와 detail row가 충돌하면 안 된다.
- 영어 minimum score가 없어도 requirement 언급이 있으면 `english_requirement`는 채운다.
- source가 옛 URL에서 live URL로 바뀌었으면 반드시 `source_url`까지 새 URL로 수정한다.

### 6.4 `site_detail_cost_items`

핵심 컬럼:

- `item_key`
- `amount_text`
- `amount_numeric`
- `currency`
- `cadence`
- `residency_scope`
- `delivery_scope`
- `effective_period_text`
- `note`
- `source_url`
- `page_current_id`

규칙:

- tuition page나 tuition PDF가 별도로 있으면 그쪽을 우선한다.
- program page 본문에 공식 비용이 있으면 program page를 source로 써도 된다.
- dead tuition URL을 guessed로 추가했다가 404면, cost row를 절대 그 page에 연결하지 않는다.

### 6.5 `site_data_programs.cost_structure / total_cost`

- `cost_structure='total_program'`
  - 공식 학교 웹사이트가 전체 프로그램 총액을 직접 공개한 경우만 사용한다.
  - `total_cost`에 금액을 넣고 `total_cost_note`에 근거 문구를 남긴다.
- `cost_structure='rate_only'`
  - 공식 학교 웹사이트가 `per_credit`, `per_term`, `per_semester`, `per_year`만 공개하고 전체 프로그램 총액은 공개하지 않을 때 사용한다.
  - 이 경우 화면 `total_cost_usd`는 비운다.
- 학점당/학기당 금액만 있을 때 임의 계산 total을 넣지 않는다.

## 7. provenance 규칙

### 7.1 source page 저장 규칙

반드시 지킨다.

- 수집에 실제 사용한 URL만 저장한다.
- guessed URL을 넣었다가 dead임이 확인되면 `is_active=false`로 내린다.
- dead URL row는 남겨도 되지만, detail row가 참조하면 안 된다.
- `crawl_note`에는 dead URL 사유와 실제 live source를 적는다.

예시:

- `dead guessed URL from provenance backfill; actual live source is /admissions/apply/international-students/`

### 7.2 `source_url`와 `page_current_id`

아래 두 조건이 동시에 맞아야 한다.

1. `source_url`은 실제 근거 페이지 URL이다.
2. `page_current_id`는 바로 그 `source_url`에 대응하는 `site_data_pages_current.id`다.

허용되지 않는 상태:

- `source_url`은 live URL인데 `page_current_id`는 404 page
- `source_url`은 dead guessed URL
- `page_current_id`가 `NULL`

### 7.3 SSL / 인증서 오류

공식 live URL인데 일반 fetch가 SSL verify error로 실패할 수 있다.

이 경우:

1. 브라우저로 live 여부 확인
2. 진짜 공식 페이지가 맞으면 수동 snapshot 저장 고려
3. `crawl_note`에 `SSL verify bypass` 사실을 적는다
4. 단, HTML이 실제 프로그램/요구사항 본문인지 확인하고 저장한다

SSL 오류 자체를 이유로 provenance를 포기하지 않는다.

## 8. conflict 처리 규칙

### 8.1 deadline 충돌

공식 소스끼리 마감일이 다르면:

1. 더 이른 날짜를 저장
2. `final_deadline_note`에 충돌 사실을 남김
3. `site_followup_status='needs_followup'`

예시:

- program page는 `October 1`
- catalog는 `September 1`
- 저장값: `September 1`
- note: `Program page shows October 1, catalog shows September 1. Stored earlier date conservatively.`

### 8.2 URL 충돌

예전에 존재했지만 지금 dead인 guessed URL이 보이면:

1. 실제 data row의 `source_url`가 그 dead URL을 가리키는지 확인
2. 그렇다면 live 대체 URL을 다시 찾아 저장
3. old dead URL row는 `is_active=false`
4. `crawl_note`에 `actual live source is ...`를 남긴다

### 8.3 값 충돌

같은 학교의 다른 공식 페이지가 서로 다른 수치를 주면:

- requirements는 admissions / application instructions를 우선
- 비용은 tuition page / official PDF를 우선
- outcomes는 student achievement / attrition page를 우선
- 그래도 해결 안 되면 note에 충돌을 남기고 `needs_followup`

## 9. 검증 쿼리

### 9.1 학교별 provenance 집계

```sql
select
  p.program_id,
  sp.school_name,
  count(distinct pc.id) as pages_current_count,
  count(distinct ps.id) as snapshots_count,
  count(distinct pr.id) filter (where pr.page_current_id is not null) as prereq_linked_count,
  count(distinct ce.id) filter (where ce.page_current_id is not null) as cert_linked_count,
  count(distinct es.id) filter (where es.page_current_id is not null) as english_linked_count,
  count(distinct ci.id) filter (where ci.page_current_id is not null) as cost_linked_count
from public.site_data_programs p
join public.school_programs sp on sp.id = p.program_id
left join public.site_data_pages_current pc on pc.program_id = p.program_id
left join public.site_data_page_snapshots ps on ps.page_current_id = pc.id
left join public.site_detail_prerequisites pr on pr.program_id = p.program_id
left join public.site_detail_certifications ce on ce.program_id = p.program_id
left join public.site_detail_english_scores es on es.program_id = p.program_id
left join public.site_detail_cost_items ci on ci.program_id = p.program_id
where p.program_id = :program_id
group by p.program_id, sp.school_name;
```

### 9.2 해당 학교 detail row의 `page_current_id` 누락 확인

```sql
select 'prereq' as kind, count(*) as null_count
from public.site_detail_prerequisites
where program_id = :program_id and page_current_id is null
union all
select 'cert', count(*)
from public.site_detail_certifications
where program_id = :program_id and page_current_id is null
union all
select 'english', count(*)
from public.site_detail_english_scores
where program_id = :program_id and page_current_id is null
union all
select 'cost', count(*)
from public.site_detail_cost_items
where program_id = :program_id and page_current_id is null;
```

### 9.3 dead URL 참조 확인

```sql
with bad_pages as (
  select id, page_url
  from public.site_data_pages_current
  where program_id = :program_id
    and (fetch_status <> 'fetched' or is_active = false)
)
select 'prereq' as kind, count(*) as bad_ref_count
from public.site_detail_prerequisites d
left join bad_pages b on b.id = d.page_current_id or b.page_url = d.source_url
where d.program_id = :program_id and b.id is not null
union all
select 'cert', count(*)
from public.site_detail_certifications d
left join bad_pages b on b.id = d.page_current_id or b.page_url = d.source_url
where d.program_id = :program_id and b.id is not null
union all
select 'english', count(*)
from public.site_detail_english_scores d
left join bad_pages b on b.id = d.page_current_id or b.page_url = d.source_url
where d.program_id = :program_id and b.id is not null
union all
select 'cost', count(*)
from public.site_detail_cost_items d
left join bad_pages b on b.id = d.page_current_id or b.page_url = d.source_url
where d.program_id = :program_id and b.id is not null;
```

종료 기준:

- 위 쿼리의 `bad_ref_count`가 전부 `0`

## 10. 이번 수집에서 실제로 발생한 오류와 재발 방지 규칙

### 10.1 final row만 먼저 넣고 source snapshot을 안 남긴 오류

문제:

- 최근 수집 학교들에 `site_data_programs`는 있었지만 `pages_current/snapshots`가 비어 있었다.

재발 방지:

- final 입력 전에 source page 등록과 fetch를 먼저 한다.

### 10.2 dead guessed URL을 근거처럼 연결한 오류

문제:

- Maryland / UAB / Arkansas State에서 guessed URL을 provenance backfill하면서 dead URL이 생겼다.

재발 방지:

- 404 URL은 절대 evidence source로 연결하지 않는다.
- 실제 값이 들어간 detail row는 live official URL만 참조한다.

### 10.3 `source_url`와 `page_current_id` 불일치

문제:

- `source_url`는 live program page인데 `page_current_id`는 404 tuition URL에 연결될 수 있었다.

재발 방지:

- provenance 연결 후 반드시 dead URL 참조 검증 쿼리를 실행한다.

### 10.4 old URL을 그대로 믿은 오류

문제:

- 학교 사이트 개편으로 예전 URL이 404가 되었는데, 예전 기억으로 backfill하면 잘못 연결된다.

재발 방지:

- 현재 live URL을 브라우저 또는 fetch 결과로 다시 확인한다.
- old URL은 inactive history로만 남긴다.

## 11. 작업 완료 시 보고 형식

학교 1개를 끝내면 아래 항목만 짧게 보고한다.

1. 어떤 학교를 처리했는지
2. `site_data_programs`에 넣은 핵심값
3. 어떤 detail row를 몇 건 넣었는지
4. 어떤 공식 URL을 source로 저장했는지
5. `pages_current/snapshots`와 `page_current_id` 연결이 정상인지
6. 남은 빈값과 follow-up 여부

## 12. 최종 체크리스트

아래 체크리스트를 통과하면 학교 1개 작업을 닫는다.

- 공식 source URL을 최소 1개 이상 저장했다
- `pages_current`와 `snapshots`가 있다
- 수집에 실제 사용한 URL만 active 상태로 남아 있다
- `site_data_programs` 값이 official source와 맞다
- `site_detail_*` row가 모두 `source_url`과 `page_current_id`를 가진다
- dead URL 참조가 없다
- conflict는 note에 남겼다
- `site_followup_status`가 맞다

이 체크리스트를 통과하지 못하면 다음 학교로 넘어가지 않는다.
