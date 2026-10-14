# CRNA MVP Development Plan

Date: 2026-03-05  
Version: v1

## Note

This file is the initial summary version.  
For the detailed and actively maintained plan set, use:

- `docs/README.md`
- `docs/00_통합_개발계획서_v2.md`
- `docs/01_MVP_요구사항_범위.md`
- `docs/02_데이터_ETL_정규화_명세.md`
- `docs/03_DB_스키마_초안.md`
- `docs/04_API_명세_MVP.md`
- `docs/05_배치_SLA_운영_런북.md`
- `docs/06_로드맵_WBS_KPI_리스크.md`

## 1. Objective

Build a reliable CRNA school information service where users can search, filter, compare, and track requirement changes using a single source of truth database fed by scheduled data collection.

## 2. Final Decisions (Locked)

- Product mode: Non-login read-only MVP (no auth, no personal account).
- Backend stack: Python 3.12, FastAPI, PostgreSQL 16.
- Runtime architecture: Monorepo with two separated processes.
- API process: Serves read APIs only.
- Collector process: Runs daily collection, parsing, normalization, and upsert.
- Freshness SLA: Daily full verification with fast snapshot-hash comparison and diff-based updates.

## 3. Scope

In scope:
- CSV seed ingestion and normalization.
- Relational schema and migrations.
- Daily collector pipeline with snapshot + diff tracking.
- Read APIs for search/filter/detail/compare/change history.
- Basic operations: scheduler, logs, failure handling, and quality reports.

Out of scope:
- User authentication and personalization.
- Payment/subscription.
- SOP/CV coaching features.
- Advanced community intelligence automation.

## 4. System Architecture

Components:
- `api` (FastAPI): read endpoints only.
- `collector` (Python worker): batch execution for data updates.
- `postgres` (SSOT): normalized data + snapshots + change history.
- `object storage` (optional in MVP): raw HTML/snapshot payload archive.

Flow:
- User request -> `api` -> `postgres` query -> response with source + `last_verified_at`.
- Daily batch -> `collector` -> load source -> normalize -> hash compare -> upsert changed rows -> write `change_events`.

## 5. Data Model v1

Core tables:
- `schools`
- `programs`
- `admission_requirements`
- `prerequisites`
- `program_prerequisites`
- `cert_requirements`
- `deadlines`
- `sources`
- `snapshots`
- `change_events`

Model principles:
- Postgres is the SSOT after ingestion.
- Keep `notes_raw`/raw payload separated from structured fields.
- Every derived value must be linked to origin source.
- `snapshots.content_hash` drives change detection.

## 6. Source Data Contract (Current CSV)

Observed characteristics:
- File: `data/raw/crna_schools_seed.csv`
- Total rows: 151
- School data rows: 139
- Columns: 54
- Mixed content: school rows + helper/meta rows (weight/filter section at tail)

Contract rules for ETL:
- Ingest only rows where `State` and `School` are both non-empty.
- Skip helper rows like `필터링 조건` and weighting summary rows.
- Normalize enum-like fields (`GRE`, `Degree`, `Rolling`, prerequisite flags).
- Preserve long text fields as raw notes with source pointer.

## 7. Normalization Rules (v1)

- `GRE`: map to `required`, `not_required`, `conditional`.
- `Degree`: map to canonical enum (`DNP`, `DNAP`, `DNP_NA`, `OTHER`).
- Yes/no/conditional flags: map `O/X/R/...` to canonical boolean or tri-state enums.
- Cost: parse numeric USD value when possible; keep original text in raw field.
- Dates/months: standardize to machine-readable format and keep original text.
- ICU requirement: split duration (numeric) and accepted-unit note text.
- Recommendation: split required count and free-text detail.

## 8. API Specification (MVP)

- `GET /schools`: search and filter by location, degree, GRE, cost range, prerequisites.
- `GET /schools/{id}`: school + program detail, requirements, sources, `last_verified_at`.
- `POST /schools/compare`: compare multiple schools side-by-side.
- `GET /changes`: recent changed fields by date range.
- `GET /health`: readiness and DB connectivity.

Response requirements:
- Include source URL(s) for major fields.
- Include last verification timestamp.
- Return normalized value and raw note when applicable.

## 9. Execution Plan (4 Weeks)

Week 1:
- Finalize ERD and migrations.
- Implement CSV reader and row classifier.
- Implement base normalization library.
- Seed initial data into Postgres.

Week 2:
- Implement collector batch pipeline.
- Add snapshot hash generation and diff writer.
- Add data quality checks and daily batch report output.

Week 3:
- Implement read APIs (`/schools`, `/schools/{id}`, `/compare`, `/changes`).
- Add paging, filtering, and response schema validation.
- Add API integration tests.

Week 4:
- Wire scheduler (daily run).
- Add structured logging and failure retry policy.
- Add runbook for failure handling and manual correction flow.
- Perform production-readiness checklist and freeze MVP.

## 10. Testing and Validation

- Unit tests: normalization rules, parser edge cases, hash/diff behavior.
- Integration tests: ETL to DB correctness and idempotent rerun.
- API tests: filter correctness, compare output consistency, schema contracts.
- Data QA checks: missing required fields, invalid enums, impossible date/month values.

## 11. Operations and Reliability

- SLA: one full verification run every day.
- Optimization: compare with latest snapshot hash, update only changed records.
- Failure policy: retry failed jobs, keep failed source list for manual review.
- Monitoring: track success rate, changed-row count, parse error count, run duration.

## 12. Risks and Mitigations

- Source format drift: isolate parser rules per source and maintain fallback raw capture.
- Ambiguous CSV values: store normalized + raw side-by-side.
- Long unstructured notes: avoid over-normalization in v1; preserve text and annotate confidence.
- Batch latency growth: use incremental updates and parallel fetch where safe.

## 13. Definition of Done (MVP)

- Daily collector run completes successfully and writes snapshot/diff records.
- Read APIs serve search/filter/detail/compare/change history from normalized DB.
- Major fields expose source and last verification timestamp.
- Seed CSV can be fully re-ingested idempotently.
- Basic runbook and monitoring metrics are documented.
