# application_open 재조사 운영 큐

## 목적

`site_data_programs.application_open`이 비어 있는데 `final_deadline`은 채워진 학교를 다시 조사하기 위한 작업 큐다.

핵심 전제:
- `final_deadline`이 있다고 해서 `application_open`도 반드시 공식 사이트에 공개되는 것은 아니다.
- 많은 학교가 `마감일만` 게시하고, 오픈일은 `currently open`, `application available`, `opens in July`, `mid-August`처럼만 적는다.
- 따라서 재조사 목표는 `빈 값을 억지로 채우는 것`이 아니라, `공식 exact date가 실제로 있는지 확인`하는 것이다.

## 현재 현황

- 대상 학교 수:
  - `application_open is null`
  - `final_deadline is not null`
  - 합계 `58`
- 상태 분포:
  - `ready`: `41`
  - `needs_followup`: `17`
  - `needs_browser`: `1`

원인 유형 분포:
- `other_note`: `26`
- `deadline_only_no_open_published`: `16`
- `no_note`: `0`
- `currently_open_no_date`: `3`
- `month_known_day_unknown`: `1`
- `historical_pattern_only`: `1`
- `reopen_or_next_cycle_notice`: `1`

## 해석 기준

### 1. 바로 채울 가능성이 높은 경우

- 공식 페이지가 `reopen on Feb 1`, `opens in July`, `mid-August`, `currently open`, `application available`처럼 말하는 경우
- 브라우저로 탭/아코디언/iframe/announcement를 더 보면 exact date가 나올 가능성이 있다

### 2. 재조사해도 null 유지 가능성이 높은 경우

- 공식 페이지가 명시적으로 `does not publish a separate application open date`인 경우
- deadline만 반복적으로 공개하고 open date는 안 주는 학교들

### 3. 다시 봐야 하는 진짜 누락 후보

- `application_open_note` 자체가 비어 있는 경우
- 이전 수집 때 deadline만 넣고 open 쪽 note를 생략했을 가능성이 있다

## 재조사 우선순위

### Tier 1. exact date를 찾을 가능성이 높은 학교

이 그룹은 브라우저 재확인 우선순위다.

- `Goldfarb School of Nursing at Barnes-Jewish College Nurse Anesthesia Program`
  - 공식 문구: `Application opens: July`
  - 부족한 점: 일자 없음
- `University of California Davis Nurse Anesthesia Program`
  - 공식 문구: `open August 2026`, `mid-August`
  - 부족한 점: exact date 없음
- `Geisinger/Commonwealth University of Pennsylvania - Bloomsburg Nurse Anesthesia Program`
  - 공식 문구: `application is available online`
  - 부족한 점: exact open date 없음, cycle labeling 충돌
- `Florida Gulf Coast University Nurse Anesthesiology Program`
  - 공식 문구: `current cycle is open in NursingCAS`
  - 부족한 점: exact open date 없음
- `University of Wisconsin-Oshkosh College of Nursing Nurse Anesthesia Emphasis`
  - 공식 문구: `application is available through Dec. 1`
  - 부족한 점: open date 없음
- `Mount Marty University Graduate Program in Nurse Anesthesiology`
  - 공식 문구: historically opens in February
  - 부족한 점: current cycle exact date 없음

### Tier 2. note 누락 학교

이 그룹은 이번 패스에서 모두 정리됐다.

- `no_note = 0`

### Tier 3. 공식 deadline만 공개하는 경향이 강한 학교

이 그룹은 재조사해도 `application_open = null` 유지 가능성이 높다.

- `Johns Hopkins School of Nursing DNP Nurse Anesthesia Program`
- `Florida International University Nicole Wertheim College of Nursing and Health Sciences Anesthesiology Nursing Program`
- `University of Pittsburgh School of Nursing Nurse Anesthesia Program`
- `University of Southern Mississippi Nurse Anesthesia Program`
- `Lincoln Memorial University Caylor School of Nursing Nurse Anesthesia Concentration`
- `UPMC Hamot School of Anesthesia/Gannon University`
- `University of Nevada Las Vegas Nurse Anesthesia Program`
- `InterAmerican University of Puerto Rico Doctorate in Nurse Anesthesia Practice`
- `Drexel University Nurse Anesthesia Program`
- `Rush University College of Nursing Nurse Anesthesia Program`
- `Texas Christian University School of Nurse Anesthesia`
- `Cleveland Clinic Foundation Frances Payne Bolton School of Nursing Case Western Reserve University School of Nurse Anesthesia`
- `Frances Payne Bolton School of Nursing Program of Nurse Anesthesia Case Western Reserve University`
- `Franciscan Missionaries of Our Lady University Nurse Anesthesia Program`
- `Fairfield University Nurse Anesthesia Program`
- `Old Dominion University Ellmer School of Nursing Nurse Anesthesia Program`
- `National University Fresno Nurse Anesthesia Program`
- `University of Louisville Nurse Anesthesia Program`
- `University of Kansas Nurse Anesthesia Program`
- `Saint Mary's University of Minnesota Graduate Program in Nurse Anesthesiology`
- `Doctor of Nurse Anesthesia Practice Program School of Nursing at Georgetown University`
- `University of Detroit Mercy Graduate Program of Nurse Anesthesia`
- `University of Evansville Nurse Anesthesia Program`
- `University of Illinois Chicago Nurse Anesthesia Program`
- `Independence Health System School of Anesthesia at St Vincent College`
- `University of Michigan-Flint Nurse Anesthesia Program`

### Tier 4. 공식적으로 open date 미공개로 봐도 무방한 학교

이 그룹은 현재 note가 이미 충분하다.

- `Cedar Crest College Nurse Anesthesia Program`
- `Clarkson College Nurse Anesthesia Program`
- `Charleston Area Medical Center/University of Charleston Doctorate of Nurse Anesthesia Practice Program`
- `New Mexico State University Nurse Anesthesiology DNP Program`
- `Lourdes University DNP Nurse Anesthesia Program`
- `Southern Illinois University Edwardsville Nurse Anesthesia Specialization`
- `The University of Alabama at Birmingham School of Nursing Post-BSN to DNP Pathway for Nurse Anesthesia`
- `Louisiana State University Health Sciences Center (LSUHSC) School of Nursing Nurse Anesthesia Option`
- `Boston College William F. Connell School of Nursing Nurse Anesthesia Program`
- `University of Texas Jane and Robert Cizik School of Nursing at Houston Nurse Anesthesia Division`
- `Newman University Nurse Anesthesia Program`
- `Bryan College of Health Sciences School of Nurse Anesthesia`
- `Columbia University School of Nursing Program in Nurse Anesthesia`
- `Carolinas Medical Center Nurse Anesthesia Program/UNCC`
- `Murray State University DNP Program, Nurse Anesthesia`
- `St. Luke's University Health Network/DeSales University Nurse Anesthesia Program`

## 실행 규칙

- 학교 `1개`씩만 본다
- 먼저 `site_data_pages_current`의 active source를 재검토한다
- 부족하면 같은 공식 도메인 안에서만 추가 페이지를 찾는다
- 브라우저 확인이 필요하면 Playwright MCP를 사용한다
- exact `YYYY-MM-DD`가 공식적으로 확인될 때만 `application_open`을 채운다
- 월만 있거나 `currently open`만 있으면 `application_open`은 비우고 note만 정교화한다
- 추정으로 `deadline - n개월` 같은 역산 입력은 금지한다

## 재조사 시작 순서

다음 패스는 아래 순서가 효율적이다.

1. `Integrated Anesthesia Associates' Nurse Anesthesia Program of Hartford`
   - 완료: `application_open=2026-02-01` 반영
2. `Goldfarb School of Nursing at Barnes-Jewish College Nurse Anesthesia Program`
3. `University of California Davis Nurse Anesthesia Program`
4. `Geisinger/Commonwealth University of Pennsylvania - Bloomsburg Nurse Anesthesia Program`
5. `Florida Gulf Coast University Nurse Anesthesiology Program`
6. `University of Wisconsin-Oshkosh College of Nursing Nurse Anesthesia Emphasis`
7. `Mount Marty University Graduate Program in Nurse Anesthesiology`
8. Tier 3/4는 note 정교화 위주로 처리

최근 반영된 학교:
- `The University of Arizona College of Nursing Nurse Anesthesiology Program`
  - `application_open=2026-06-01`
  - `final_deadline=2026-08-01`
- `The University of Tennessee at Chattanooga /Erlanger Health System Nurse Anesthesia Concentration`
  - `application_open=2026-01-21`
  - `final_deadline=2026-03-13`
- `The University of Akron Nurse Anesthesia Program`
  - `final_deadline=2026-08-01`로 보정
- `The University of Iowa College of Nursing Anesthesia Nursing Program`
  - `final_deadline=2026-06-01`로 보정
- `Ohio`, `UTSA`, `Wake`, `UT Knoxville`, `Scranton`
  - `application_open_note` 보강 완료

## 운영 상태

- 이 문서는 완료 리포트가 아니라 현재 active 운영 큐다.
- `application_open is null + final_deadline is not null`가 아직 `58`개 남아 있으므로 root `docs/`에 유지한다.
- `application_open_note blank = 0`이라 수집 방치 상태는 아니고, 상당수는 `공식 미공개` 또는 `exact date 미확인` 상태다.

## 결론

이 누락은 전부 수집 실수는 아니다. 상당수는 학교 공식 페이지가 open date를 실제로 공개하지 않아서 생긴 null이다.

다만 아래는 다시 조사할 가치가 높다.
- open month는 보였는데 exact day가 없는 학교
- `currently open`만 있는 학교
- note 자체가 비어 있는 학교

이 문서를 기준으로 다음 패스는 `학교 1개씩` exact open date 존재 여부만 다시 판정하면 된다.
