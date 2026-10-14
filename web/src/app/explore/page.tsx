import Link from "next/link";

import { fetchExplorerDataset, type ExplorerDatasetResponse } from "@/shared/api";

import ExplorerWorkspace from "./_components/workspace";
import { parseExplorerFilters } from "./_lib/search-state";

import styles from "./page.module.css";

type QueryValue = string | string[] | undefined;
type SearchParams = Record<string, QueryValue>;

export default async function ExplorePage({
  searchParams,
}: {
  searchParams: Promise<SearchParams>;
}) {
  const resolved = await searchParams;
  const filters = parseExplorerFilters(resolved);

  let dataset: ExplorerDatasetResponse | null = null;
  let error: string | null = null;

  try {
    dataset = await fetchExplorerDataset();
  } catch (err) {
    error = err instanceof Error ? err.message : "Failed to load explorer workspace";
  }

  const allItems = dataset?.items ?? [];
  const total = dataset?.total ?? 0;
  return (
    <section className={styles.shell}>
      <div className={styles.header}>
        <div>
          <p className="kicker">Explore</p>
          <h1 className={styles.title}>Detailed admissions screening for CRNA programs</h1>
          <p className={styles.lead}>
            Narrow schools by deadlines, GRE thresholds, English exams, certifications, and prerequisite coverage. This workspace is built for fast table-based filtering once discovery is done.
          </p>
        </div>
        <div className={styles.headerActions}>
          <div className={styles.headerStat}>
            <span>Programs loaded</span>
            <strong>{total}</strong>
          </div>
          <Link className={styles.headerLink} href="/">
            Return to schools
          </Link>
        </div>
      </div>

      {error ? <div className="error-banner">API error: {error}</div> : null}

      <ExplorerWorkspace allItems={allItems} initialFilters={filters} />
    </section>
  );
}
