# 완료 리포트: Internal Test UI + Observability

작성일: 2026-03-05

## 완료 범위

- Next.js 웹 앱 초기화(`web/`)
- MVP 화면 4종 구현
  - `/` 학교 목록/필터/비교선택
  - `/schools/{id}` 학교 상세
  - `/compare` 비교 보드
  - `/changes` 변경이력
- API 관측성 강화
  - JSON 구조화 로그
  - `x-request-id` 추적
  - `GET /ready`
  - HTTP 예외 표준 응답(`request_id` 포함)
- 내부 실행 스크립트 추가
  - `scripts/dev_etl.sh`
  - `scripts/dev_api.sh`
  - `scripts/dev_web.sh`
  - `scripts/dev_all.sh`
- 문서 업데이트
  - 기술 스펙/운영 방식/API 계약/실행 가이드 최신화

## 완료 기준 결과

- 내부 테스트 모드(비로그인)에서 백엔드-프론트 수직 연동 완료
- API 상태/지표 엔드포인트로 관측 가능 상태 확보
- nginx/systemd 없이 스크립트만으로 실행 가능

## 잔여 이슈

- DQ 경고(비정형 ICU/마감일 표현) 잔여
- `/changes` 데이터는 실제 ETL 변경 이벤트가 누적될 때 의미가 커짐
- 운영 리포트 고도화(내부 프론트 대시보드 연동)는 다음 작업에서 구체화 필요

## 산출물

- 코드: `src/crna_platform/api.py`, `web/src/app/*`, `web/src/lib/api.ts`, `scripts/*.sh`
- 문서: `docs/00_통합_개발계획서_v2.md`, `docs/04_API_명세_MVP.md`, `docs/08_로컬_실행_가이드.md`
