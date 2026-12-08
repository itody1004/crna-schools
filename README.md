# CRNA Schools

An open data platform for comparing U.S. nurse anesthesia (CRNA) programs.

Admission requirements for the 150+ accredited nurse anesthesia programs in the U.S. are spread across individual school websites and change every year. This project collects them from the COA accreditation list and school sites, normalizes them into one schema, and serves them through an API and a map-based web app so applicants can search and compare programs in one place.

## Features

- Ingests the COA list of accredited programs and a seed dataset of program requirements
- Normalizes prerequisite courses, GRE policies and other admission requirements
- Crawls official school pages and keeps a manual review queue for uncertain matches
- FastAPI backend as the single data gateway; the browser never talks to the database directly
- Next.js web app: map-centered search, school detail pages, side-by-side comparison

## Stack

- Backend: Python 3.12, FastAPI, SQLAlchemy, PostgreSQL (Supabase works as a managed Postgres)
- Frontend: Next.js, TypeScript
- Tests: pytest

## Repository layout

- `src/backend/` - API, ingest, normalization and database code (entry point: `src/backend/app.py`)
- `web/` - Next.js frontend
- `tests/` - Python tests
- `data/` - raw inputs (`data/raw/crna_schools_seed.csv`, COA accredited program list)
- `scripts/` - local run and data operation scripts
- `docs/` - design notes, schema and runbooks (currently in Korean; see `docs/README.ko.md`)

## Quick start

```bash
git clone https://github.com/itody1004/crna-schools.git
cd crna-schools
cp .env.example .env.local      # set DATABASE_URL to your PostgreSQL instance

python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"
(cd web && npm install)

scripts/dev/all.sh              # API on :8000, web on :3002
```

Initial data load:

```bash
scripts/ops/bootstrap_initial_load.sh
```

Run tests:

```bash
.venv/bin/pytest
```

## Data sources

Program data comes from public sources: the Council on Accreditation of Nurse Anesthesia Educational Programs (COA) list of accredited programs and each school's official website. That information remains the property of its publishers. Always confirm requirements with the school before applying.

## Contributing

Issues and pull requests are welcome, especially data corrections for specific programs. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Code is released under the [MIT License](LICENSE).
