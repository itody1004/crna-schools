# CRNA 서비스 개발 문서 세트

이 폴더는 현재 운영 중인 기준 문서와, 과거 설계/완료 리포트를 분리 보관하는 문서 세트다.
현재 유효한 기준 문서는 루트 `docs/`에 두고, 현재 구조와 맞지 않는 문서는 `docs/archive/`로 이동한다.

## 문서 구성

- `00_통합_개발계획서_v2.md`: 목표, 아키텍처, 최종 기술 스펙
- `01_MVP_요구사항_범위.md`: 현재 내부 프리뷰 범위와 향후 유료 서비스 방향
- `02_데이터_ETL_정규화_명세.md`: 데이터 계약, ETL, 정규화, 품질 규칙
- `03_DB_스키마.md`: 테이블/관계/인덱스/제약 조건 설계
- `04_API_명세_MVP.md`: 상태/조회/비교/내부 동기화 API 계약
- `05_배치_SLA_운영_런북.md`: 일배치, 장애대응, 모니터링 운영 기준
- `06_로드맵_WBS_KPI_리스크.md`: 실행 WBS, KPI, 리스크 관리
- `07_DB_DDL_v1.sql`: v2 단일 초기화 SQL (신규 DB는 이 파일 1회 실행만으로 완료)
- `08_로컬_실행_가이드.md`: 로컬 API/WEB/내부 동기화 task 실행 명령
- `09_백엔드_구조_가이드.md`: 백엔드 폴더/모듈/DB 계층 구조 안내
- `11_접근제어_및_유료화_방향.md`: backend-authoritative 접근 제어와 유료화 방향
- `12_site_data_수집_설계.md`: 학교 홈페이지 수집의 manual-first 설계와 컬럼 거버넌스
- `13_site_data_로컬_작업_기준서.md`: site_data 수동 수집/입력/중복 방지/상태 기록을 위한 로컬 스키마 캐시
- `14_site_data_수집_실행_매뉴얼.md`: 새 세션에서도 같은 순서와 provenance 규칙으로 수집을 재현하기 위한 실제 작업 매뉴얼
- `18_application_open_재조사_운영큐.md`: `final_deadline`은 있지만 `application_open`이 비어 있는 학교를 다시 조사하는 현재 운영 큐
- `21_서비스_확장_전략.md`: 현재 데이터 자산을 기반으로 한 서비스 라인업, 상품 구조, 단계별 출시 우선순위
- `../scripts/dev/api.sh`: API 실행
- `../scripts/dev/web.sh`: Web 실행(기본 3002)
- `../scripts/dev/all.sh`: API + Web 동시 실행
- `../scripts/ops/site_data_pilot.sh`: 사이트 데이터 pilot crawl
- `../scripts/ops/site_data_add_page.sh`: 검색엔진/수동 조사로 찾은 추가 페이지 등록
- `../scripts/ops/site_data_add_schema_gap.sh`: 수집 중 발견한 새 컬럼/구조 요구 기록

아카이브:
- `archive/mvp-development-plan.v1.md`: 초기 요약 계획서(아카이브)
- `archive/CRNA_서비스_개발기획서_v1.md`: 기존 원본 서비스 기획서(아카이브)
- `archive/ideas/*`: 초기 아이디어/브레인스토밍 문서
- `archive/completed/*`: 완료된 감사/설계/작업 리포트
- `archive/completed/16_site_data_audit_2026-03-11.md`: site_data 전체 감사 결과
- `archive/completed/17_site_detail_prerequisites_audit_2026-03-11.md`: prerequisite legacy 감사 결과
- `archive/completed/19_prerequisite_composite_key_audit_2026-03-14.md`: composite prerequisite key 전수 감사 결과
- `archive/completed/20_prerequisite_v2_설계_초안_2026-03-14.md`: prerequisite v2 도입 전 설계 초안
- `archive/completed/10_Supabase_DB_이전_계획.md`: Supabase cutover 완료 후 보관용 이전/롤백 playbook
- `archive/migrations/*`: pre-reset 레거시 migration
- `archive/next/*`: 구형 next-phase 초안

## 확정 의사결정

- 현재는 내부 검증용 프리뷰로 운영한다
- 장기적으로는 인증 + 결제 entitlement 기반의 비공개 서비스로 전환한다
- 백엔드는 `FastAPI + PostgreSQL` 고정
- 프론트는 `Next.js(App Router)` 고정
- 실행 구조는 `단일 backend 프로세스 + 내부 동기화 task`로 운영
- 데이터 최신성은 `일 1회 전체 검증`
- 최적화는 source 단위 재실행 멱등성 보장 중심으로 운영
- School Search 상세를 주요 속성 소스로 사용
- COA 표는 accreditation 보강 및 closure 근거 소스로 사용
- 학교 공식 사이트는 `site_data_*`에 수집하고, AI는 후보만 만들며 최종 데이터는 수동 확정한다
- 브라우저는 backend만 호출하고 DB/Data API를 직접 호출하지 않는다
- Supabase는 1차적으로 managed Postgres로만 사용한다
- 운영은 스크립트 + source freshness/리뷰 큐 + 구조화 로그 기반으로 진행하며 `nginx/systemd`는 보류

## DB 카테고리/네이밍 규칙

- 활성 앱 스키마:
  - `public`: canonical 학교/프로그램 row + School Search/COA current/snapshots + aliases + review queue
- 후속 확장 후보:
  - `community`: 커뮤니티 데이터
  - `analytics`: 통계/지표 데이터

- 네이밍:
  - 테이블: `snake_case` + 복수형
  - FK: `{entity}_id`
  - 원문 필드: `_raw`
  - 상태/분류 필드: `_status`, `_type`

## 권장 읽기 순서

1. `00_통합_개발계획서_v2.md`
2. `01_MVP_요구사항_범위.md`
3. `02_데이터_ETL_정규화_명세.md`
4. `03_DB_스키마.md`
5. `04_API_명세_MVP.md`
6. `09_백엔드_구조_가이드.md`
7. `11_접근제어_및_유료화_방향.md`
8. `12_site_data_수집_설계.md`
9. `13_site_data_로컬_작업_기준서.md`
10. `14_site_data_수집_실행_매뉴얼.md`
11. `21_서비스_확장_전략.md`
12. `05_배치_SLA_운영_런북.md`
13. `06_로드맵_WBS_KPI_리스크.md`
14. `07_DB_DDL_v1.sql`
15. `08_로컬_실행_가이드.md`

## 문서 운영 규칙

- 스키마 변경 시 `02`, `03`, `04`를 동시에 업데이트
- SLA 변경 시 `01`, `05`, `06`을 동시에 업데이트
- 제품 방향/접근 정책 변경 시 `00`, `01`, `04`, `11`을 동시에 업데이트
- 작업 완료 리포트가 현재 구조와 어긋나면 `archive/`로 이동한다
- 구형/대체 문서는 `archive/`로 이동
