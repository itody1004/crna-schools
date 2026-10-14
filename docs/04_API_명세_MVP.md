# API 명세 (MVP)

Backend Base URL:
- `http://127.0.0.1:8000`

브라우저 호출 경로:
- `web`에서는 same-origin `/api/backend/*` 프록시 사용

## 1. GET /health

응답:
- `status`
- `db`
- `sources`
  - `school_search_rows`
  - `school_search_latest_fetched_at`
  - `coa_rows`
  - `coa_latest_fetched_at`

## 2. GET /ready

응답:
- `status`
- `db_ok`
- `school_search_ready`
- `coa_ready`
- `sources`

## 3. GET /schools

목적:
- 학교 목록 검색/필터
- WEB 홈 자동 추가 로딩 리스트

Query params:
- `q`
- `state`
- `degree`
- `gre`
- `rolling`
- `lifecycle`
- `cost_min`, `cost_max`
- `page`, `page_size`
- `sort`

응답:
- `items[]`
- `pagination`

## 4. GET /schools/map

목적:
- 맵 렌더링용 경량 좌표 조회

응답:
- `points[]`
- `summary`

## 5. GET /schools/{id}

응답:
- `school`
- `programs[]`
- `school_search_id`
- `school_search_payload_json`
- `coa_payload_json`
- School Search derived detail fields
- COA derived accreditation fields

메모:
- 현재 상세 응답은 `site_data_programs`와 `site_detail_prerequisites_v2`를 포함한 curated projection을 primary detail에 반영한다.
- prerequisite는 `AND / OR / combined / broad requirement / policy-only` 구조를 가진다.

## 6. POST /schools/compare

Request:
- `ids: string[]`
- `fields?: string[]`

응답:
- `columns[]`
- `rows[]`

메모:
- compare 응답은 prerequisite overview를 함께 내려준다.

## 7. POST /internal/tasks/daily-sync

응답:
- `task`
- `executed_at_utc`
- `school_search`
- `coa`
- `geo`

## 8. GET /internal/ops/summary

응답:
- `lifecycle_counts`
- `geo`
- `storage`
  - `site_data_programs`
  - `site_detail_certifications`
  - `site_data_pages_current`
  - `site_data_page_snapshots`
  - `site_detail_english_scores`
  - `site_detail_prerequisites`
  - `site_detail_cost_items`
- `sources`
  - `site_data_latest_fetched_at`
  - `site_data_page_rows`
  - `site_data_verified_rows`
  - `site_data_needs_browser_profiles`
- `reviews`

## 9. 공통 규칙

- 시간은 `ISO-8601 UTC`
- 에러 응답은 `code`, `message`, `request_id`
- 모든 응답 헤더에 `x-request-id`

## 10. 접근 정책 메모

- 현재는 내부 프리뷰 단계라 조회 route가 열려 있다.
- 장기적으로는 backend 인증/권한/결제 entitlement 검사를 통과한 요청만 허용한다.
