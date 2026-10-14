import Link from "next/link";

import { fetchSchoolMap, fetchSchools, type LifecycleStatus, type SchoolListResponse, type SchoolMapResponse } from "@/shared/api";

import HomeResultsPanel from "./_home/_components/results-panel";
import HomeSearchForm from "./_home/_components/search-form";
import SchoolMapPanel from "./_home/_components/map-panel";
import type { SchoolMapPoint } from "./_home/_components/us-school-map";
import { buildHomeFilterQuery, DEFAULT_HOME_SIMPLE_FILTERS, type HomeSimpleFilterValues } from "./_home/_lib/search";

import styles from "./page.module.css";

type QueryValue = string | string[] | undefined;
type SearchParams = Record<string, QueryValue>;

const PAGE_SIZE = 8;

function first(value: QueryValue): string | undefined {
  if (Array.isArray(value)) {
    return value[0];
  }
  return value;
}

function readPositiveInt(value: string | undefined, fallback: number): number {
  if (!value) {
    return fallback;
  }
  const parsed = Number.parseInt(value, 10);
  return Number.isFinite(parsed) && parsed > 0 ? parsed : fallback;
}

function formatPercent(value: number): string {
  const total = value * 100;
  return `${Math.round(total)}%`;
}

function parseCoordinate(value: number | string | null | undefined): number | null {
  if (typeof value === "number" && Number.isFinite(value)) {
    return value;
  }
  if (typeof value === "string") {
    const parsed = Number.parseFloat(value);
    return Number.isFinite(parsed) ? parsed : null;
  }
  return null;
}

function toStatus(lifecycle: LifecycleStatus): SchoolMapPoint["status"] {
  if (lifecycle === "closing_announced") return "closing";
  if (lifecycle === "inactive") return "inactive";
  return "active";
}

function toMapPoint(item: {
  id: string;
  name: string;
  city: string;
  state: string;
  lat: number;
  lng: number;
  status: LifecycleStatus;
}): SchoolMapPoint | null {
  const lat = parseCoordinate(item.lat);
  const lng = parseCoordinate(item.lng);
  if (lat === null || lng === null) {
    return null;
  }
  return {
    id: item.id,
    name: item.name,
    city: item.city,
    state: item.state,
    lat,
    lng,
    status: toStatus(item.status),
  };
}

export default async function HomePage({
  searchParams,
}: {
  searchParams: Promise<SearchParams>;
}) {
  const resolved = await searchParams;

  const q = first(resolved.q) ?? "";
  const state = first(resolved.state) ?? "";
  const degree = first(resolved.degree) ?? "";
  const gre = first(resolved.gre) ?? "";
  const sort = first(resolved.sort) ?? DEFAULT_HOME_SIMPLE_FILTERS.sort;
  const page = readPositiveInt(first(resolved.page), 1);

  const filters: HomeSimpleFilterValues = {
    q,
    state,
    degree,
    gre,
    sort,
  };
  const filterQuery = buildHomeFilterQuery(filters);

  const listQuery = new URLSearchParams(filterQuery);
  listQuery.set("page", String(page));
  listQuery.set("page_size", String(PAGE_SIZE));

  let pageData: SchoolListResponse | null = null;
  let mapData: SchoolMapResponse | null = null;
  let error: string | null = null;

  try {
    const [paged, mapped] = await Promise.all([
      fetchSchools(listQuery),
      fetchSchoolMap(filterQuery),
    ]);
    pageData = paged;
    mapData = mapped;
  } catch (err) {
    error = err instanceof Error ? err.message : "Failed to load schools";
  }

  const pageItems = pageData?.items ?? [];
  const pagination = pageData?.pagination ?? null;
  const mapPoints = (mapData?.points ?? []).map(toMapPoint).filter((item): item is SchoolMapPoint => item !== null);
  const totalFiltered = mapData?.summary.total_filtered ?? 0;
  const coordinatesReady = mapData?.summary.coordinates_ready ?? 0;
  const activeCount = mapData?.summary.active_count ?? 0;
  const closingCount = mapData?.summary.closing_count ?? 0;
  const inactiveCount = mapData?.summary.inactive_count ?? 0;
  const geocodedRatio = totalFiltered === 0 ? 0 : coordinatesReady / totalFiltered;
  const filterQueryString = filterQuery.toString();

  return (
    <section className={styles.shell}>
      <div className={styles.hero}>
        <div>
          <p className="kicker">Official source explorer</p>
          <h1 className={styles.heroTitle}>Map-led CRNA school search</h1>
          <p className={styles.heroCopy}>
            Start broad here. Use the national map and the card flow to discover schools, then move into the advanced
            explorer when you need more exact requirement filtering.
          </p>
          <div className={styles.heroActions}>
            <Link className={styles.heroPrimaryLink} href="/explore">
              Open advanced explorer
            </Link>
            <Link className={styles.heroSecondaryLink} href="/ops">
              View ops health
            </Link>
          </div>
        </div>
        <div className={styles.heroStats}>
          <div className={styles.heroStat}>
            <span>Total</span>
            <strong>{totalFiltered}</strong>
          </div>
          <div className={styles.heroStat}>
            <span>Mapped</span>
            <strong>{coordinatesReady}</strong>
          </div>
          <div className={styles.heroStat}>
            <span>Closing</span>
            <strong>{closingCount}</strong>
          </div>
        </div>
      </div>

      {error ? <div className="error-banner">API error: {error}</div> : null}

      <section className={styles.mapPanel}>
        <div className={styles.panelHeader}>
          <div>
            <p className="kicker">National map</p>
            <h2 className={styles.panelTitle}>See the spread before you narrow the list</h2>
          </div>
          <div className={styles.inlineStats}>
            <span className={styles.metricPill}>active {activeCount}</span>
            <span className={styles.metricPill}>closing {closingCount}</span>
            {inactiveCount > 0 ? <span className={styles.metricPill}>inactive {inactiveCount}</span> : null}
          </div>
        </div>
        <div className={styles.mapStage}>
          <SchoolMapPanel points={mapPoints} />
        </div>
        <div className={styles.mapFooter}>
          <p className={styles.microCopy}>
            Stored coordinates currently cover {formatPercent(geocodedRatio)} of the filtered schools.
          </p>
          <Link className="linkish" href="/explore">
            Need detailed filters? Open the explorer.
          </Link>
        </div>
      </section>

      <HomeSearchForm initialFilters={filters} key={filterQueryString || "search-default"} totalFiltered={totalFiltered} />

      <HomeResultsPanel
        filterQueryString={filterQueryString}
        initialItems={pageItems}
        initialPagination={pagination}
        key={`${filterQueryString || "results-default"}:page:${page}`}
        pageSize={PAGE_SIZE}
      />
    </section>
  );
}
