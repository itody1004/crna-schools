# 데이터 ETL, 정규화 명세

## 1. source 역할

- `school_search`
  - 외부 카탈로그/기본 구조 source
- `coa`
  - accreditation source
- `site_data`
  - 학교 홈페이지 기준 수동 확정 보강 source
- `geo`
  - 지도 좌표 보강

원칙:
- 세 source는 한 테이블에 강제 merge하지 않는다.
- 연결축은 `public.school_programs.id` 하나다.
- 최종 출력 우선순위는 읽기 계층에서 계산한다.

## 2. 적재 대상

- `public.school_programs`
- `public.school_search_current`
- `public.school_search_snapshots`
- `public.coa_current`
- `public.coa_snapshots`
- `public.program_aliases`
- `public.match_review_queue`
- `public.site_data_programs`
- `public.site_detail_certifications`
- `public.site_detail_prerequisites`
- `public.site_detail_prerequisites_v2`
- `public.site_detail_english_scores`
- `public.site_detail_cost_items`
- `public.site_data_pages_current`
- `public.site_data_page_snapshots`

## 3. 파이프라인

### 3.1 School Search

`ingest.school_search.loader.run_school_search_current_load`

- bootstrap 또는 seed 없음: state sweep 수행
- daily: 저장된 `school_search_id`와 `detail_url`로 직접 refresh
- 결과 저장:
  - `school_search_current`
  - `school_search_snapshots`
- canonical row 정렬:
  - `school_programs`
- alias 반영:
  - `program_aliases`

### 3.2 COA

`ingest.coa.loader.run_coa_current_load`

- COA current 표 파싱
- 결과 저장:
  - `coa_current`
  - `coa_snapshots`
- deterministic match면 `coa_current.program_id` 직접 할당
- 이름 차이는 `program_aliases`에 반영
- ambiguous/unmatched는 `match_review_queue`
- 명시적 closure만 `closing_announced`

### 3.3 Geo

`ingest.geo.sync.run_school_location_sync`

- `school_programs` 기준 geocode
- provenance:
  - `geo_source`
  - `geo_confidence`
  - `geo_query`

### 3.4 site_data

`ingest.site_data.loader.run_site_data_pilot`

- School Search `Website`를 seed URL로 사용
- 같은 도메인에서 관련 페이지 확보
- 결과 저장:
  - `site_data_pages_current`
  - `site_data_page_snapshots`
- 초기 단계에서는 자동 추출이 최종 데이터를 만들지 않음
- 사람이 페이지를 확인한 뒤 아래에 입력:
  - `site_data_programs`
  - `site_detail_certifications`
  - `site_detail_prerequisites_v2`
  - `site_detail_english_scores`
  - `site_detail_cost_items`

## 4. site_data 수집 원칙

- 페이지가 한 곳에 몰릴 수도, 여러 페이지에 흩어질 수도 있다.
- 그래서 프로그램 단위 wide table과 페이지 단위 raw snapshot을 같이 유지한다.
- `site_data_programs`는 수동 확정 wide table이다.
- 반복 구조는 별도 row 테이블만 남긴다.
  - `site_detail_certifications`
  - `site_detail_prerequisites_v2`
  - `site_detail_english_scores`
  - `site_detail_cost_items`
- crawl 상태와 URL inventory는 `site_data_pages_current` / `site_data_page_snapshots`가 담당한다.
- `site_detail_prerequisites`는 legacy 비교/감사 용도로만 유지한다.

## 5. lifecycle 규칙

- `active`
  - School Search에 존재하는 기본 상태
- `closing_announced`
  - COA에 명시적 종료 근거가 있을 때만
- `inactive`
  - source 부재로 자동 판정하지 않음
  - 수동/명시적 종료 근거 전용

COA 미매칭은 lifecycle이 아니라 `match_review_queue`에서 관리한다.

## 6. 숫자/날짜 원칙

- source raw HTML/text는 `site_data_pages_current`, `site_data_page_snapshots`에만 둔다
- `site_data_programs`, `site_detail_*`는 사람이 확인한 최종 정제본만 저장한다
- 표시용 값은 `*_text`, 정렬/필터/비교용은 companion numeric/date 컬럼으로 저장한다
- note에는 구조 문자열이나 URL을 넣지 않는다

## 7. 운영 원칙

- bootstrap: 초기 적재
- daily sync: school_search + coa + geo
- site_data: pilot/surgical 수집
- manual link: review queue 수동 확정

## 8. 접근 제어 방향

- 브라우저는 backend만 호출한다.
- Supabase Data API를 직접 노출하지 않는다.
- 향후 인증/결제 도입 후에도 `browser -> backend -> DB` 구조 유지
