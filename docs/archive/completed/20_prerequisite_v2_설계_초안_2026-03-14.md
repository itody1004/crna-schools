# prerequisite v2 설계 초안 2026-03-14

## 목적

현재 `site_detail_prerequisites`는 flat row 구조라 아래를 정확히 표현하지 못한다.

- `AND`
- `OR`
- 통합 과목
- 통합 시퀀스
- separate course 묶음
- broad prerequisite label
- 정책성 값(`no prerequisite coursework`)

따라서 raw source는 그대로 유지하고, prerequisite active layer만 별도 `v2` 테이블로 재구축한다.

## 설계 원칙

- 기존 `site_detail_prerequisites`는 즉시 드랍하지 않는다.
- `v2`를 별도 테이블로 만든다.
- UI/API는 당분간 legacy를 계속 노출한다.
- 학교별 prerequisite는 공식 source 기준으로 `1개씩` 다시 입력한다.
- `OR`는 구조화한다.
- broad requirement는 `display_label + tooltip_note`로 표현한다.
- `A&P I/II`, `two-course sequence` 같은 학기/시퀀스 정보는 `tooltip_note` 또는 `note`에 둔다.
- `no prerequisite coursework`는 여전히 `site_data_programs.has_prerequisite_coursework` / `prerequisite_policy_note`에 둔다.

## 핵심 모델

### 1. AND / OR

- 서로 다른 `rule_no`는 누적 `AND`
- 같은 `rule_no` 안에서 서로 다른 `branch_no`는 대안 `OR`
- 같은 `rule_no + branch_no` 안 여러 row는 누적 `AND`

예시:

- `Organic chemistry OR Biochemistry`
  - row 1: `rule_no=1`, `branch_no=1`, `subject_key='organic_chemistry'`
  - row 2: `rule_no=1`, `branch_no=2`, `subject_key='biochemistry'`

- `A&P sequence OR separate anatomy + physiology`
  - row 1: `rule_no=1`, `branch_no=1`, `subject_key=NULL`, `display_label='Anatomy & Physiology sequence'`, `subject_form='combined_sequence'`
  - row 2: `rule_no=1`, `branch_no=2`, `subject_key='anatomy'`
  - row 3: `rule_no=1`, `branch_no=2`, `subject_key='physiology'`

### 2. display_label / tooltip_note

`subject_key`만으로 표현하기 어려운 broad requirement는 별도 family를 만들지 않고 아래처럼 처리한다.

- `subject_key`: 원자 과목일 때만 사용
- `display_label`: 사람이 보는 라벨
- `tooltip_note`: 허용 예시/세부 규칙/예외 문구

예시:

- `advanced chemistry such as Chemistry II, Biochemistry, or Organic Chemistry`
  - `subject_key=NULL`
  - `display_label='Advanced chemistry'`
  - `tooltip_note='Chemistry II, Biochemistry, or Organic Chemistry accepted.'`

- `upper-level science or math`
  - `subject_key=NULL`
  - `display_label='Upper-level science or math'`
  - `tooltip_note='Examples include pathology, pathophysiology, advanced health assessment, statistics, physics, and calculus.'`

## 제안 테이블

```sql
CREATE TABLE IF NOT EXISTS public.site_detail_prerequisites_v2 (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  program_id UUID NOT NULL REFERENCES public.school_programs(id) ON DELETE CASCADE,
  page_current_id UUID NULL REFERENCES public.site_data_pages_current(id) ON DELETE SET NULL,

  rule_no SMALLINT NOT NULL,
  branch_no SMALLINT NOT NULL DEFAULT 1,
  row_no SMALLINT NOT NULL DEFAULT 1,

  subject_key TEXT NULL,
  subject_form TEXT NULL CHECK (
    subject_form IN (
      'atomic_course',
      'combined_course',
      'combined_sequence',
      'broad_requirement'
    )
  ),
  display_label TEXT NOT NULL,
  tooltip_note TEXT NULL,

  requirement_level TEXT NOT NULL CHECK (
    requirement_level IN ('required', 'recommended', 'optional', 'not_required', 'unknown')
  ),
  min_credits NUMERIC(5,2) NULL,
  min_grade TEXT NULL,
  lab_required BOOLEAN NULL,
  recency_note TEXT NULL,
  equivalency_note TEXT NULL,
  note TEXT NULL,
  evidence_snippet TEXT NULL,
  source_url TEXT NOT NULL,

  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

  CONSTRAINT ck_site_detail_prerequisites_v2_subject_presence
    CHECK (
      subject_key IS NOT NULL
      OR length(trim(display_label)) > 0
    )
);

CREATE INDEX IF NOT EXISTS idx_site_detail_prerequisites_v2_program_id
ON public.site_detail_prerequisites_v2 (program_id);

CREATE INDEX IF NOT EXISTS idx_site_detail_prerequisites_v2_page_current_id
ON public.site_detail_prerequisites_v2 (page_current_id);

CREATE INDEX IF NOT EXISTS idx_site_detail_prerequisites_v2_subject_key
ON public.site_detail_prerequisites_v2 (subject_key);

CREATE INDEX IF NOT EXISTS idx_site_detail_prerequisites_v2_rule_branch
ON public.site_detail_prerequisites_v2 (program_id, rule_no, branch_no, row_no);
```

## 컬럼 의미

| 컬럼 | 의미 |
|---|---|
| `rule_no` | 서로 다른 prerequisite rule block. 서로 다른 rule은 모두 충족해야 한다. |
| `branch_no` | 같은 rule 안의 대안 그룹. 서로 다른 branch는 `OR` 관계다. |
| `row_no` | 같은 branch 안의 row 순서. 같은 branch의 row는 모두 충족해야 한다. |
| `subject_key` | 원자 과목일 때만 사용. 예: `statistics`, `anatomy`, `biochemistry` |
| `subject_form` | 이 row가 원자 과목인지, 통합 과목인지, broad requirement인지 구분 |
| `display_label` | UI에서 직접 보여줄 prerequisite 라벨 |
| `tooltip_note` | 허용 예시, `A&P I/II`, `or equivalent`, broad requirement 설명 등 |

## 값 입력 규칙

### subject_key 사용

- 원자 과목이면 `subject_key` 사용
- `combined_course`, `combined_sequence`, `broad_requirement`는 기본적으로 `subject_key=NULL`
- broad requirement면 `subject_key=NULL`
- 억지 `subject_key`는 만들지 않는다

원자 key 예시:

- `statistics`
- `anatomy`
- `physiology`
- `microbiology`
- `general_chemistry`
- `inorganic_chemistry`
- `organic_chemistry`
- `biochemistry`
- `physics`
- `pharmacology`
- `pathophysiology`
- `health_assessment`
- `research`
- `writing`
- `biology`
- `social_science`

### subject_form 사용

- `atomic_course`
  - 단일 과목
- `combined_course`
  - `Anatomy and Physiology` 같은 통합 1과목
- `combined_sequence`
  - `A&P I and II`, `two-course sequence` 같은 시퀀스
- `broad_requirement`
  - `Advanced chemistry`, `Upper-level science or math` 같은 넓은 요구

## 예시 매핑

### 예시 1: Wayne State

공식 문구:
- `One Undergraduate prerequisite course (3 credit) in Anatomy and Physiology`

저장:

- `rule_no=1`
- `branch_no=1`
- `subject_key=NULL`
- `subject_form='combined_course'`
- `display_label='Anatomy and Physiology'`
- `min_credits=3`

### 예시 2: Idaho State

공식 문구:
- `2 semesters of Anatomy & Physiology or 1 semester of Physiology and 1 semester of Anatomy`

저장:

- branch 1
  - `subject_key=NULL`
  - `subject_form='combined_sequence'`
  - `display_label='Anatomy & Physiology sequence'`
- branch 2
  - `subject_key='physiology'`
  - `subject_form='atomic_course'`
  - `display_label='Physiology'`
- branch 2
  - `subject_key='anatomy'`
  - `subject_form='atomic_course'`
  - `display_label='Anatomy'`

### 예시 3: Johns Hopkins

공식 문구:
- `Undergraduate Organic Chemistry or Biochemistry`

저장:

- branch 1
  - `subject_key='organic_chemistry'`
  - `display_label='Organic chemistry'`
- branch 2
  - `subject_key='biochemistry'`
  - `display_label='Biochemistry'`

### 예시 4: Barry

공식 문구:
- `One additional upper-level science or math course`

저장:

- `subject_key=NULL`
- `subject_form='broad_requirement'`
- `display_label='Upper-level science or math'`
- `tooltip_note='Examples include pathology, pathophysiology, advanced health assessment, statistics, physics, and calculus.'`

## 오염 방지 규칙

### GPA

- 프로그램 수준 `gpa_min`, `science_gpa_min`은 계속 `site_data_programs`
- prerequisite row에는 과목별 `min_grade`만 저장
- `science GPA defined as ...` 같은 문구는 prerequisite row가 아니라 note 또는 별도 정책 문맥으로만 사용

### GRE

- GRE 관련 값은 모두 `site_data_programs`
- prerequisite row에 `GRE`, `minimum GRE`, `GRE waiver` 같은 문구가 들어오면 입력 금지

### 정책성 예외

- `no prerequisite courses`
- `no specific course or major required`
- `recommended chemistry/physics preparation`

위 문구는 detail row가 아니라 `has_prerequisite_coursework` / `prerequisite_policy_note`

## 전환 순서

1. `site_detail_prerequisites_v2` 생성
2. legacy prerequisite는 유지
3. 학교 `1개씩` 공식 source 기준으로 v2만 새로 채움
4. list/detail/filter용 reader를 v2 지원 코드로 추가
5. v2 coverage와 품질이 충분해지면 UI/API cutover
6. 마지막에만 legacy prerequisite를 내려도 되는지 결정

## 왜 subject_family를 안 넣는가

지금 필요한 건 두 가지다.

- `OR/AND` 구조화
- broad requirement를 사람이 읽을 수 있게 보존

`subject_family`를 추가하면 broad chemistry 같은 건 묶을 수 있지만, 지금 단계에서는

- `rule_no/branch_no`
- `display_label`
- `tooltip_note`

만으로도 필요한 표현이 가능하다.  
따라서 family까지 늘리지 않고 더 단순한 구조로 시작한다.

## 다음 구현 우선순위

1. DDL migration 추가
2. repository write/read path 추가
3. `misclassified single-course row` 입력 규칙부터 적용
4. 학교 155개 prerequisite 재수집 시작
