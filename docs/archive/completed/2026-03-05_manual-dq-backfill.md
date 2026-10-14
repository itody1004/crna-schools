# 완료 리포트: 수동 DQ 백필 (ICU/Deadline)

작성일: 2026-03-05

## 요청 배경

- 대상 이슈:
  - `icu_years_parse_failed` 19건
  - `deadline_window_ambiguous` 3건
  - `deadline_parse_failed` 1건
- 요구사항: 파서 개선이 아니라 수동 검토 후 직접 백필

## 수행 내용

1. 최신 ETL 런의 DQ 이슈 23건을 학교별로 원문 확인
2. ICU 연차 19건 수동 백필
   - 대부분 `1.0`, 예외: Drexel `2.0`, Rutgers `1.5`
3. 마감일 4건 수동 백필
   - `Dep 31` -> `Sep 30`
   - 교차연도 케이스:
     - Millikin: `2000-08-08` -> `2001-01-15`
     - Miami: `2000-09-01` -> `2001-02-01`
     - Minneapolis: `2000-09-01` -> `2001-08-31`
4. 해당 DQ 이슈 상태를 `resolved`로 전환
5. 최신 ETL 런 `warning_count`를 재계산하여 `0`으로 보정

## 결과

- 최신 런 기준:
  - `deadline_parse_failed`: resolved 1
  - `deadline_window_ambiguous`: resolved 3
  - `icu_years_parse_failed`: resolved 19
- 최신 `ops.etl_runs.warning_count=0`

## 참고

- 본 작업은 DB 수동 백필이다.
- ETL 로직/원천값이 동일하면 향후 재적재 시 동일 유형 이슈가 다시 생성될 수 있다.
