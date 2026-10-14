# CRNA MVP 요구사항 및 범위

## 1. 제품 정의

목표는 CRNA 학교 정보를 신뢰 가능한 raw source 기반으로 정리하고,
향후 인증 + 결제 entitlement 기반 비공개 서비스로 확장 가능한 탐색/비교 플랫폼을 구축하는 것이다.

현재 단계:
- 내부 검증용 read-only 프리뷰
- 인증/결제 없이 데이터 정확도, 조회 UX, 운영 workflow를 먼저 고정

최종 방향:
- 인증된 사용자만 접근
- 결제/구독 상태가 확인된 사용자만 학교 상세 데이터 사용 가능
- 브라우저는 backend만 호출하고, backend가 권한/결제 상태를 단일 관문으로 판단

대상 사용자:
- CRNA 지원 준비 중인 RN
- 향후 유료 구독 기반으로 학교 비교/탐색을 사용하려는 사용자

## 2. MVP 기능 범위

포함(In):
- 학교 목록 검색/필터
- 학교 상세 조회(요건, 출처, 마지막 검증시간)
- 학교 비교(N개)
- raw source 기반 운영 검증과 내부 ops 확인

제외(Out):
- 회원가입/로그인
- 북마크/개인 타임라인
- 결제/구독
- AI 코칭, 커뮤니티 분석 자동화

## 3. 사용자 시나리오

시나리오 A:
- 사용자가 `State=Texas`, `GRE=Not required`로 필터
- 결과 목록에서 3개 학교를 선택
- 비교 페이지에서 비용/학점/마감일/ICU 요건을 확인

시나리오 B:
- 사용자가 특정 학교 상세 페이지 조회
- 마지막 검증시각과 출처 URL 확인

## 4. 기능 요구사항 (FR)

- FR-01: 검색
  - 키워드(학교명/지역) 기반 검색 제공
- FR-02: 필터
  - 상태(State), 학위(Degree), GRE, 비용 범위, ICU 기간, Rolling 여부 필터 제공
- FR-03: 상세
  - 단일 학교 상세에서 요구사항, 선수과목, 인증요건, 출처와 검증시각 제공
- FR-04: 비교
  - 최소 2개, 최대 8개 학교 비교 제공
- FR-05: 데이터 투명성
  - 주요 필드에 source URL 및 `last_verified_at` 노출

## 5. 비기능 요구사항 (NFR)

- NFR-01: 최신성
  - 일 1회 전체 검증 수행
- NFR-02: 안정성
  - 배치 실패 시 구조화 로그와 source freshness/readiness 지표로 상태를 추적 가능해야 한다
- NFR-03: 추적성
  - raw payload, `fetched_at`, `public.match_review_queue`를 통해 source 상태를 추적할 수 있어야 한다
- NFR-04: 성능
  - 주요 목록 조회 API p95 500ms 이하(캐시 미적용 기준의 초기 목표)
- NFR-05: 멱등성
  - 동일 원천 데이터 재실행 시 중복 데이터 미발생

## 6. 완료 기준 (Acceptance Criteria)

- AC-01: `/schools`에서 필터 조합 10개 이상 케이스 정상 동작
- AC-02: `/schools/{id}`에서 출처 + 검증시각 반환
- AC-03: `/schools/compare`에서 선택 학교 간 동일 컬럼 정렬 비교 제공
- AC-04: `/internal/tasks/daily-sync` 수동 트리거와 `public.match_review_queue` 갱신이 정상 동작
- AC-05: 일배치 이후 `/health`, `/ready`, `/internal/ops/summary`, `public.match_review_queue`로 상태 확인 가능

## 7. 미래 방향 메모

- 현재 `GET /schools*`는 내부 검증 단계에서 무인증으로 사용하지만, 운영 서비스에서는 backend authz 대상으로 전환한다.
- 인증과 결제는 후속 단계에서 도입하되, DB 직접 노출이 아니라 backend entitlement 체크를 기본 경로로 한다.
- Supabase 도입 후에도 1차는 `managed Postgres`로만 사용하고, Auth/RLS는 후속 보안 강화 단계에서 검토한다.
