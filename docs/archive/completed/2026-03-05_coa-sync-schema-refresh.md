# 완료 리포트: COA Sync 스키마/파이프라인 반영

작성일: 2026-03-05

## 완료 범위

- `req.accreditation_current` 테이블 추가
  - 학교 단위(`program_id`) 1행 정책
  - COA 링크 컬럼(`decision_pdf_url`, `source_table_url`) 추가
- `src/crna_platform/coa_sync.py` 반영
  - COA 표 파싱
  - 프로그램명 정규화 기준 중복 제거
  - `core.programs` 매칭 후 최신 인증 데이터 업서트
  - COA 목록 페이지에서 최신 PDF 링크 자동 추출(fallback 포함)
  - 매칭 실패/모호 케이스는 `ops.dq_issues` 기록
  - COA 관련 기존 open DQ를 실행 시 자동 resolve 후 최신 결과만 open 유지
- 실행 경로 추가
  - `scripts/dev_coa_sync.sh`
  - `scripts/dev_ingest_once.sh`에 COA sync 단계 포함
  - `pyproject.toml`에 `crna-coa-sync` entrypoint 추가
- API 상세 조회 확장
  - `/schools/{id}`에 COA 인증 정보/소스 링크 포함

## 정책 확정 사항

- 별도 `ing.source_documents` 테이블은 만들지 않음
- 링크는 레코드 컬럼에 최신값만 저장
- COA 중복 학교명은 정규화명 기준으로 1건만 유지

## 실행 결과 (로컬)

- COA 표 원본 행: `154`
- 정규화 중복 제거 후: `153`
- `core.programs` 매칭 적재: `136`
- 미매칭/모호: `17` (`unmatched=9`, `ambiguous=8`)
