# 배치/SLA/운영 런북 (MVP)

## 1. 배치 운영 목표

- 일 1회 전체 검증 수행
- raw source 최신본과 canonical/alias 상태를 동기화
- 실패 시 자동 재시도 및 수동 검수 전환

## 2. 스케줄

- 모드: 내부 테스트(수동/스크립트 실행)
- 권장 주기: 하루 1회
- 권장 실행 시각: `05:00 Asia/Seoul` (내부 스케줄러 기본값)
- 실행 커맨드: `POST /internal/tasks/daily-sync`
- 실행 구성:
  - `school_search` 실행
  - `coa` 실행
  - `geo` 실행 (주소 기반 위경도 보강)
  - DB advisory transaction lock으로 중복 실행 차단
  - source별 raw current/snapshot 반영
  - COA match / alias / 리뷰 큐 갱신
  - 수동 판정이 필요한 COA 미매칭은 `public.match_review_queue`에 기록

## 3. 단계별 동작

1. `extract`
- COA 공식 표 로딩
- school search 상세 페이지 fetch

2. `transform`
- 정규화/파싱/매칭 품질검사
- 경고/오류 분리

3. `load`
- raw current/snapshot upsert 및 canonical/alias 갱신

4. `geocode`
- `public.school_programs` 기준 위경도 누락/갱신 필요 행 보강
- 1초+ 레이트리밋 기반 Nominatim 호출
- 실패 시 `geo_confidence=unknown` 및 오류 메시지 저장

5. `diff`
- snapshot/hash 기준 변경분 비교 및 리뷰 큐 갱신

6. `report`
- 실행 요약 통계 저장 및 알림 전송

## 4. SLA/SLO

- Freshness SLO: 최근 24시간 내 검증된 프로그램 비율 95% 이상
- Batch success SLO: 최근 30일 배치 성공률 99% 이상
- API availability SLO: 월 99.5% 이상

## 5. 실패 대응 정책

재시도:
- 네트워크/일시 오류는 최대 3회 지수 백오프

수동 검수 전환:
- 3회 실패 항목
- 파싱 신뢰도 임계치 이하 항목
- 필수값 누락 항목

에스컬레이션:
- 1일 누락: 운영 로그 확인
- 2일 누락: 긴급 수동 배치 수행
- 3일 누락: 신규 변경 노출 중단(안전 모드)

## 6. 모니터링 지표

- 배치 실행 시간
- 성공/실패 건수
- 변경 감지 건수
- 파싱 오류 건수
- source별 실패율
- API p95 latency

## 7. 알림 규칙

- 내부 테스트 단계에서는 우선 DB/로그 기반 리포트로 확인
- 배치 실패 시 즉시 콘솔/로그 확인
- 성공률 저하(주간 95% 미만) 및 오류 급증은 수동 리뷰

## 8. 수동 운영 절차

1. 실패 행 확인(`failed_rows`)
2. 원문 payload와 파싱 결과 비교
3. 정규화 규칙 보정 또는 소스 예외처리
4. 단일 소스 재실행
5. 변경 이벤트 재검증 후 종료

## 9. 체크리스트

- 일일: 배치 성공 여부, 변경건수 확인
- 주간: 오류 상위 원인 5개 정리
- 월간: SLA 달성률 리뷰 및 규칙 개편

## 10. 내부 테스트 실행 스크립트

- `scripts/dev/api.sh`: API 실행
- `scripts/dev/web.sh`: 프론트 실행
- `scripts/dev/all.sh`: API + 프론트 동시 실행
