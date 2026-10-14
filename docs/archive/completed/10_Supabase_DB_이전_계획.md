# Supabase DB 이전 계획

상태 메모:
- 2026-03-08 기준 Supabase cutover는 완료됐다.
- 현재 `.env.local`의 `DATABASE_URL`은 `SUPABASE_SESSION_DATABASE_URL`을 참조한다.
- 이 문서는 향후 재이관/롤백/재현용 playbook으로 유지한다.

## 1. 결정

- 1차 목표는 `Supabase = managed Postgres`로만 사용한다.
- 인증, Storage, RLS, Edge Functions 이전은 이번 범위에서 제외한다.
- 애플리케이션 구조는 그대로 유지한다.
  - `FastAPI + SQLAlchemy + raw source ingest + Next.js`
- 핵심 학교 데이터 접근은 계속 backend가 통제한다.
- 향후 Auth/결제 도입 후에도 브라우저가 직접 DB/Data API를 조회하는 방향으로 바꾸지 않는다.

## 2. 현재 구조

현재 활성 앱 테이블은 `public` 스키마만 사용한다.

- `school_programs`
- `school_search_current`
- `school_search_snapshots`
- `coa_current`
- `coa_snapshots`
- `program_aliases`
- `match_review_queue`

이전 전 별도 스키마로 운영되던 source/ops 테이블은 migration으로 정리되었고, 현재 Supabase에는 남아 있지 않다.

## 3. 접속 정책

- 현재 서버는 IPv6를 지원하지 않는다.
- 따라서 Supabase direct DB host는 사용하지 않는다.
- 현재 앱 런타임은 `Session pooler (5432)`를 사용한다.
- 향후 IPv6 지원 서버로 이전하면 direct connection은 다시 검토할 수 있다.

현재 세션 풀러 예시:
- `postgresql+psycopg://postgres.<project_ref>:***@aws-1-us-west-1.pooler.supabase.com:5432/postgres?sslmode=require`

## 4. 환경 변수 정책

현재 `.env.local`에는 아래를 둔다.

- `SUPABASE_PROJECT_URL`
- `SUPABASE_PROJECT_REF`
- `SUPABASE_DB_PASSWORD`
- `SUPABASE_DIRECT_DATABASE_URL`
- `SUPABASE_SESSION_DATABASE_URL`
- `DATABASE_URL=$SUPABASE_SESSION_DATABASE_URL`

## 5. 적용된 migration

1. `docs/07_DB_DDL_v1.sql`
- 최종 단순 스키마
- `public` 기준 신규 DB 초기화 SQL

2. `docs/archive/migrations/2026-03-08_simplify_public_schema.sql`
- 기존 `core/raw_*` 데이터를 단순 `public` 구조로 복사한 초기 migration
- 현재는 archive 참고용

3. `docs/archive/migrations/2026-03-08_split-source-tables-and-aliases.sql`
- 초기 generic source 구조를 `school_search_*`, `coa_*`, `program_aliases` 구조로 재분해
- 현재는 archive 참고용

## 6. 검증 기준

확인 항목:
- `public.school_programs = 155`
- `public.school_search_current = 155`
- `public.school_search_snapshots = 155`
- `public.coa_current = 153`
- `public.coa_snapshots = 153`
- `public.program_aliases = 308`
- `public.match_review_queue = 19`

샘플 검증:
- AdventHealth University
- Clarkson College

애플리케이션 smoke:
- `/health`
- `/ready`
- `/schools`
- `/schools/map`
- `/schools/{id}`

## 7. 재이관 절차

1. 대상 Supabase에 `docs/07_DB_DDL_v1.sql` 적용
2. old schema를 가진 source DB라면 `docs/archive/migrations/2026-03-08_simplify_public_schema.sql`도 먼저 적용
3. `tools/migration/supabase_cutover.py` 또는 대응 shell script로 data copy
4. `tools/migration/verify_supabase_cutover.py`로 row count + 샘플 상세 검증
5. `.env.local`의 `DATABASE_URL`을 대상 세션 풀러 URL로 교체
6. API / WEB 재시작 후 smoke test

## 8. extension 설명

현재 우리 DDL에서 직접 요구하는 것은 사실상 `pgcrypto` 하나다.

이유:
- `gen_random_uuid()`를 사용한다.

현재 Supabase 프로젝트에서는 cutover 전에 추가로 설치해야 할 extension이 없다.

## 9. 롤백 계획

- Supabase 전환 후 문제 발생 시 이전 dump/manifest와 Supabase 백업을 기준으로 복구한다.
- 재이관이 필요하면 `SOURCE_DATABASE_URL`과 `TARGET_DATABASE_URL`을 명시해 cutover tool을 다시 실행한다.
- 로컬 Postgres fallback은 더 이상 운영 경로에 포함하지 않는다.

## 10. 이번 단계에서 하지 않는 것

- Supabase Auth 이전
- `supabase-js` 기반 데이터 접근 전환
- RLS 정책 설계
- Edge Functions 이전
- 백엔드에서 Supabase 전용 SDK 도입

## 11. 이후 단계와의 정합성

- 이번 단계는 DB 호스팅 이전이다.
- 이후 인증/결제 단계가 오더라도 현재 선택은 충돌하지 않는다.
- 향후 추가되는 것은 주로 아래다.
  - 사용자 인증
  - entitlement/결제 상태 검사
  - route 보호 정책
- 데이터 접근의 기본 경로는 계속 `browser -> backend -> DB`로 유지한다.
