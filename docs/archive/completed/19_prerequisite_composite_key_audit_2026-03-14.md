# prerequisite composite key 감사 2026-03-14

## 목적

`site_detail_prerequisites.subject_key`에 저장된 복합 key 중, 실제로 DB 레벨에서 분해해야 하는 `AND` 성격과 별도 `OR` 모델이 필요한 성격을 구분한다.

이번 감사는 저장된 공식 current source와 live official page를 다시 확인해, `_`가 들어간 key를 전부 같은 방식으로 처리하면 안 된다는 점을 확인하는 데 목적이 있다.

## 대상 key

실제 검토 대상은 아래 6개다.

- `anatomy_physiology`
- `chemistry_organic_or_biochemistry`
- `chemistry_flexible`
- `chemistry_physics`
- `social_science`
- `upper_level_science_math`

아래 key는 `_`가 들어가도 현재는 표준 snake_case 원자 key로 본다.

- `chemistry_general`
- `chemistry_organic`
- `health_assessment`

## 결론 요약

- `anatomy_physiology`: bulk split 금지
- `chemistry_organic_or_biochemistry`: bulk split 금지
- `chemistry_flexible`: broad category 유지
- `chemistry_physics`: 현재 row 1건만 있고 문구가 모호해 즉시 분해 금지
- `social_science`: broad category 유지
- `upper_level_science_math`: broad category 유지

즉, 현재 선행 과제는 `subject_key` 단위 일괄 분해가 아니라 row 단위 재분류다.

## anatomy_physiology 조사 결과

이 key는 실제로 아래 의미가 섞여 있다.

- 통합 A&P 1개 과목
- A&P I/II 통합 시퀀스
- separate anatomy + physiology
- 통합 시퀀스 또는 separate 둘 다 허용
- science GPA 계산용 과목군 설명

대표 예시:

- `Bryan`
  - 공식 source는 `Anatomy`, `Physiology` separate course와 `Anatomy/Physiology (in lieu of separate courses)`를 같이 허용
  - 즉 separate와 combined alternative가 함께 있다
- `Carson-Newman`
  - `Anatomy & Physiology I and II`
  - 통합 A&P 시퀀스에 가깝다
- `Idaho State`
  - `2 semesters of Anatomy & Physiology or 1 semester of Physiology and 1 semester of Anatomy`
  - explicit `OR`가 섞여 있다
- `Wayne State`
  - `One Undergraduate prerequisite course in Anatomy and Physiology`
  - 하나의 통합 과목이다
- `Franciscan Healthcare`
  - `4 credits of anatomy/physiology`
  - 통합 과목/블록에 가깝다

### 판단

`anatomy_physiology`를 전부 `anatomy` + `physiology`로 쪼개면 과요건을 과장하거나 의미를 바꾸는 row가 많다.

따라서:

- 일괄 분해 금지
- row 단위로만 재분류
- `A&P I/II`, `combined course`, `or separate courses` 같은 설명은 계속 `note` 또는 `equivalency_note`에 둔다

## chemistry_organic_or_biochemistry 조사 결과

이 key도 실제로 아래 의미가 섞여 있다.

- 진짜 `organic chemistry OR biochemistry`
- 실제로는 `organic chemistry only`
- 실제로는 `biochemistry only`
- broader chemistry requirement
- `chemistry + organic/biochem` 혼합 규칙

대표 예시:

- 진짜 `OR`
  - `Johns Hopkins`
  - `Oakland`
  - `Rocky Vista`
  - `UTSA`
  - `UTMB`
  - `Wayne`
  - `VCU`
- 단일 과목으로 봐야 하는 row
  - `OHSU`: `Biochemistry course`
  - `Albany`: `Organic Chemistry I`
  - `Endeavor/DePaul`: `College level Organic Chemistry`
- broad/flexible chemistry
  - `Barry`
  - `Geisinger`
  - `Saint Mary's`
  - `TCU`
  - `USC`
  - `Idaho State`

### 판단

이 key는 지금 바로 bulk split 하면 안 된다.

먼저 필요한 건:

- row 단위 재분류
- 진짜 `OR` row와 misclassified single-course row 분리
- 이후 `OR` 저장 모델 설계

## 즉시 안전한 수정 범위

현재 바로 손대도 안전한 것은 `misclassified single-course row`뿐이다.

예:

- `OHSU` -> `biochemistry`
- `Albany` -> `chemistry_organic`
- `Endeavor/DePaul` -> `chemistry_organic`

이 외 `OR` 또는 broad chemistry row는 현재 구조에서 바로 분해하지 않는다.

## 후속 작업 순서

1. `anatomy_physiology` 28개 row를 row 단위로 분류
   - `combined course`
   - `combined sequence`
   - `separate courses`
   - `alternative rule`
   - `gpa framework only`
2. `chemistry_organic_or_biochemistry` 32개 row를 row 단위로 분류
   - `true_or`
   - `single_course_organic`
   - `single_course_biochemistry`
   - `broad_flexible_chemistry`
   - `mixed_rule`
3. `single course`로 명확한 row부터 DB retype
4. 그 다음 `OR` 저장 모델 설계

## 운영 기준

- `_`가 들어갔다고 모두 합성 key는 아니다
- `AND`처럼 보여도 실제 source 문구를 다시 확인하기 전에는 bulk split 금지
- `OR`는 현재 구조로는 안전하게 표현할 수 없으므로 row-level 재분류 후 별도 설계
- `A&P I/II`, `two-course sequence`, `combined course acceptable` 같은 학기/시퀀스 정보는 `note`에만 둔다
