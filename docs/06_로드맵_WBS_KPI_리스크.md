# 로드맵, WBS, KPI, 리스크 관리

## 0. 진행 현황 (2026-03-08 기준)

완료:
- raw-source first 스키마/적재/조회 구조 정리
- `src/backend` 구조를 `api / application / ingest / db / runtime` 기준으로 재구성
- `tools/`, `scripts/`, `tests/` 정리
- 웹 same-origin backend 프록시 적용
- 맵/리스트 분리 및 자동 추가 로딩 전환
- geo 좌표 전체 백필 완료
- Supabase DB cutover 완료
- review queue를 `public.match_review_queue`로 단순화

진행 중:
- 유료/비공개 서비스 전환을 위한 접근 제어 원칙 문서화
- 운영 검수 흐름과 review queue 정리

참조:
- DB 이전 기록: `docs/archive/completed/10_Supabase_DB_이전_계획.md`
- 접근 제어/유료화 방향: `docs/11_접근제어_및_유료화_방향.md`

## 1. 다음 단계 로드맵

### Phase A: Access Control Groundwork

- backend-authoritative 접근 제어 기준 확정
- user/session/entitlement 모델 초안
- route별 보호 수준 정의
- 운영자 전용 기능과 사용자 전용 기능 분리 기준 수립

산출물:
- 접근 제어 정책 문서
- 보호 대상 엔드포인트 분류표

### Phase B: Paid Service Readiness

- 결제 연동 전제의 entitlement 검사 흐름 정의
- 내부 프리뷰와 유료 사용자 응답 범위 차등 정책 정의
- 감사 로그/운영 로그 범위 정의

산출물:
- entitlement 설계 초안
- 운영 감사 항목 정의

### Phase C: Ops Review Hardening

- COA review queue 운영 절차 정리
- 수동 보정/수동 링크 작업을 ops 화면에서 추적 가능하게 확장
- source 변화 감지와 DQ 대응 절차 고도화

산출물:
- review workflow 정리 문서
- 운영 대시보드/리포트 개선안

## 2. WBS (작업 분해)

- Track A: Data Infra
  - A1 Supabase schema 준비
  - A2 데이터 이관
  - A3 검증 및 rollback 점검

- Track B: Access Control
  - B1 사용자/세션 모델 정의
  - B2 entitlement 정책 정의
  - B3 backend route 보호 정책 정의

- Track C: Product/API
  - C1 user-facing query API 보호 전환
  - C2 ops/user 기능 경계 분리
  - C3 응답 범위 차등화

- Track D: Ops
  - D1 review queue 운영 절차
  - D2 로그/감사 항목 확정
  - D3 장애 대응 및 cutover 운영

## 3. KPI

데이터/마이그레이션:
- cutover 후 row count 일치율 100%
- 샘플 학교 상세 비교 불일치 0건
- cutover 후 1회 daily sync 성공

서비스:
- 검색 API p95
- 상세 API p95
- 보호 대상 엔드포인트 무인가 접근 차단율

운영:
- review queue 처리 리드타임
- 수동 검수 backlog
- batch success rate

## 4. 리스크 매트릭스

- R1: Supabase cutover 불일치
  - 영향: 높음
  - 대응: row count 검증, 샘플 학교 비교, rollback URL 유지

- R2: 비공개 데이터가 인증 이전 경로로 과노출
  - 영향: 높음
  - 대응: backend-authoritative 정책 문서화, 공개/내부 route 재분류

- R3: review queue 운영 누락
  - 영향: 중간
  - 대응: ops 기준 workflow 정리, 수동 작업 이력화

- R4: session pooler 환경에서 연결/성능 이슈
  - 영향: 중간
  - 대응: connection 정책 문서화, smoke test 및 추후 direct 재평가

## 5. 다음 마일스톤 체크리스트

- Supabase schema 반영 완료
- app schema data 이관 완료
- `public.match_review_queue` 포함 이력 보존 확인
- 핵심 API smoke test 통과
- backend-authoritative 접근 제어 방향 문서화 완료
- 유료화 전환 시 backend gate 유지 원칙 확정
