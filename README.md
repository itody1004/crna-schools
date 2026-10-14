# CRNA Schools Platform

CRNA 학교 데이터 탐색/비교를 위한 내부 프리뷰 및 향후 유료 전환 서비스 프로젝트.

현재 상태:
- 내부 검증용 read-only 프리뷰
- raw-source first 데이터 플랫폼
- 브라우저는 backend만 호출하고 DB를 직접 접근하지 않음

제품 방향:
- 최종적으로는 인증 + 결제 entitlement 기반의 비공개 서비스
- 핵심 학교/요건 데이터는 공개 데이터셋처럼 직접 노출하지 않음
- Supabase는 1차적으로 managed Postgres로 사용하고, Auth는 후속 단계에서 도입
- 현재 서버는 IPv6를 지원하지 않으므로 Supabase 접속은 session pooler(5432)를 기준으로 한다
- 현재 `.env.local` 기본 `DATABASE_URL`은 Supabase session pooler를 가리킨다
- `school_search_id` 같은 외부 source 식별자는 Supabase `public.school_search_current.school_search_id`에 저장된다
- 학교 공식 사이트는 `site_data_*` 테이블로 pilot 수집을 시작했고, 현재는 수동 검수 중심 보강 source다

주요 설계 원칙:
- 브라우저는 `web` same-origin 경로(`/api/backend/*`)만 호출한다.
- Next.js 서버가 backend로 프록시하고, backend가 유일한 데이터 게이트가 된다.
- 향후 Auth/결제 도입 후에도 데이터 접근 통제는 backend에서 먼저 수행한다.
- 자세한 방향은 `docs/10_Supabase_DB_이전_계획.md`, `docs/11_접근제어_및_유료화_방향.md`를 본다.

## Repository Layout

- `src/`: FastAPI, ingest, DB 모듈, 정규화 코드
  - Python 패키지 루트: `src/backend`
  - 서버 진입점: `src/backend/app.py`
  - 조회/워크플로: `src/backend/application/*`
  - ingest: `src/backend/ingest/*`
  - 런타임: `src/backend/runtime/*`
  - DB 계층:
    - 연결: `src/backend/db/sqlalchemy/connection.py`
    - 계약(쿼리 DTO): `src/backend/db/contracts/catalog.py`
    - 저장소(역할 정합): `src/backend/db/repositories/{catalog,sources,ops}`
    - 카탈로그 조회 저장소: `src/backend/db/repositories/catalog/{list,detail,compare}.py`
- `tests/`: Python 테스트
- `web/`: Next.js 프론트엔드
- `docs/`: 계획서/명세/완료 리포트
- `scripts/`: 로컬 실행 스크립트
- `data/`: 원본/가공 데이터

비고:
- `.local_inspect/`는 과거 조사/실험 산출물 보관용이며 런타임 입력으로 사용하지 않는다.

## Root Folder Rule

루트에는 실행 진입점과 상위 폴더만 둔다.
파일이 늘어나면 먼저 도메인 폴더(`data/`, `docs/`, `scripts/`)로 배치한다.

## Quick Start

```bash
cd /home/kun/apps/crna-schools
cp .env.example .env.local

# api
/home/kun/apps/crna-schools/scripts/dev/api.sh

# web (default 3002)
/home/kun/apps/crna-schools/scripts/dev/web.sh

# api + web
/home/kun/apps/crna-schools/scripts/dev/all.sh

# 학교 좌표 동기화 1회 실행
/home/kun/apps/crna-schools/scripts/dev/school_location_sync_once.sh

# 사이트 데이터 pilot crawl
/home/kun/apps/crna-schools/scripts/ops/site_data_pilot.sh --limit 5 --offset 0

# 검색엔진/수동 조사로 찾은 추가 페이지 등록
/home/kun/apps/crna-schools/scripts/ops/site_data_add_page.sh \
  --program-id <program_id> \
  --url 'https://example.edu/program/admissions' \
  --page-type admissions

# 특정 학교만 다시 fetch
/home/kun/apps/crna-schools/scripts/ops/site_data_pilot.sh --program-id <program_id>
```

개발 기본 포트:
- API: `8000`
- WEB: `3002`

브라우저에서 발생하는 API 호출은 WEB same-origin 프록시(`/api/backend/*`)를 거친다.

현재 기본 UX:
- 결과 카드는 8개 단위로 자동 추가 로딩된다.
- 맵 마커는 hover 시 요약을 보여주고, click 시 학교 상세로 이동한다.

주요 웹 경로:
- `/` : 지도 중심 학교 탐색
- `/schools/<id>` : 학교 상세
- `/ops` : 내부 운영 상태
