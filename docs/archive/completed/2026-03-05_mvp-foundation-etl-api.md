# 완료 리포트: MVP Foundation + ETL/API v1

작성일: 2026-03-05

## 완료 범위

- 로컬 PostgreSQL 설치 및 `crna_platform_dev` DB 생성
- 초기 DDL 적용(`docs/07_DB_DDL_v1.sql`)
- Python 프로젝트 골격 생성(`src/crna_platform`)
- CSV ETL v1 구현
  - 행 분류(`school_data/helper_meta/empty`)
  - 정규화(GRE/학위/요건 플래그/날짜/비용/ICU)
  - 업서트 + snapshot + DQ 기록
- API v1 구현
  - `GET /health`
  - `GET /schools`
  - `GET /schools/{id}`
  - `POST /schools/compare`
  - `GET /changes`
- 로컬 실행 가이드 문서화(`docs/08_로컬_실행_가이드.md`)
- 기본 단위테스트 작성(`tests/test_normalization.py`)

## 완료 기준 결과

- CSV school_data 행 139건 -> DB 적재 139건 완료
  - `core.schools=139`
  - `core.programs=139`
  - `req.admission_requirements=139`
  - `ing.snapshots=139`
- ETL 재실행 멱등성 확인
  - 마지막 실행 기준: `changed_rows=0`, `failed_rows=0`
- API 스모크 테스트
  - `/health` 200
  - `/schools` 200
  - `/schools/{id}` 200
  - `/schools/compare` 200
  - `/changes` 200

## 잔여 품질 이슈 (DQ)

최신 ETL 경고:
- `icu_years_parse_failed`: 19
- `deadline_window_ambiguous`: 3
- `deadline_parse_failed`: 1

설명:
- 원천 CSV 자체의 비정형 값(연도/범위/서술형)이 포함되어 발생
- 데이터는 적재되며, 해당 항목은 DQ 이슈로 추적됨

## 산출물 참조

- 스키마/DDL: `docs/03_DB_스키마_초안.md`, `docs/07_DB_DDL_v1.sql`
- 실행 방법: `docs/08_로컬_실행_가이드.md`
- 코드: `src/crna_platform/*`
