"use client";

import Link from "next/link";
import { useEffect, useRef, useState, useTransition } from "react";

import { fetchSchools, type SchoolListItem, type SchoolListResponse } from "@/shared/api";

import styles from "@/app/page.module.css";


type Props = {
  initialItems: SchoolListItem[];
  initialPagination: SchoolListResponse["pagination"] | null;
  filterQueryString: string;
  pageSize: number;
};

function formatCost(value: number | null): string {
  if (value === null) {
    return "n/a";
  }
  const hasCents = Math.abs(value % 1) > 0.000001;
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    minimumFractionDigits: hasCents ? 2 : 0,
    maximumFractionDigits: hasCents ? 2 : 0,
  }).format(value);
}

function lifecyclePillClass(value: SchoolListItem["crna_lifecycle_status"]): string {
  if (value === "active") {
    return "pill good";
  }
  if (value === "closing_announced") {
    return "pill alert";
  }
  return "pill";
}

function lifecycleLabel(value: SchoolListItem["crna_lifecycle_status"]): string {
  if (value === "closing_announced") {
    return "closing";
  }
  return value;
}

function formatGreLabel(value: SchoolListItem["gre_requirement_type"]): string | null {
  if (!value) {
    return null;
  }
  if (value === "required" || value === "conditional") {
    return "GRE required/conditional";
  }
  if (value === "not_required") {
    return "GRE not required";
  }
  if (value === "preferred") {
    return "GRE preferred";
  }
  return "GRE unknown";
}

function formatRollingLabel(value: SchoolListItem["rolling_status"]): string | null {
  if (value === "rolling") {
    return "Rolling admissions";
  }
  if (value === "dated") {
    return "Fixed deadline";
  }
  if (value === "unknown") {
    return "Deadline style unknown";
  }
  return null;
}

function formatDeadlineLabel(item: SchoolListItem): string | null {
  if (item.application_deadline_raw) {
    return `Deadline ${item.application_deadline_raw}`;
  }
  return null;
}

function formatIcuLabel(value: number | null): string | null {
  if (value == null) {
    return null;
  }
  const years = Number(value);
  return `ICU ${years % 1 === 0 ? years.toFixed(0) : years.toFixed(1)} yr`;
}

function formatEnglishLabel(value: string | null): string | null {
  if (!value || value === "unknown") {
    return null;
  }
  return `English ${value}`;
}

export default function HomeResultsPanel({
  initialItems,
  initialPagination,
  filterQueryString,
  pageSize,
}: Props) {
  const [items, setItems] = useState(initialItems);
  const [pagination, setPagination] = useState(initialPagination);
  const [error, setError] = useState<string | null>(null);
  const [isPending, startTransition] = useTransition();
  const sentinelRef = useRef<HTMLDivElement | null>(null);
  const requestInFlightRef = useRef(false);
  const loadMoreRef = useRef<() => void>(() => undefined);

  const hasMore = pagination ? pagination.page < pagination.total_pages : false;

  useEffect(() => {
    loadMoreRef.current = () => {
      if (!pagination || !hasMore || isPending || requestInFlightRef.current) {
        return;
      }

      requestInFlightRef.current = true;
      const nextPage = pagination.page + 1;
      startTransition(() => {
        const query = new URLSearchParams(filterQueryString);
        query.set("page", String(nextPage));
        query.set("page_size", String(pageSize));

        void fetchSchools(query)
          .then((res) => {
            setItems((current) => [...current, ...res.items]);
            setPagination(res.pagination);
            setError(null);
          })
          .catch((err) => {
            setError(err instanceof Error ? err.message : "Failed to load more schools");
          })
          .finally(() => {
            requestInFlightRef.current = false;
          });
      });
    };
  }, [filterQueryString, hasMore, isPending, pageSize, pagination, startTransition]);

  useEffect(() => {
    const node = sentinelRef.current;
    if (!node || !hasMore || typeof IntersectionObserver === "undefined") {
      return;
    }

    const observer = new IntersectionObserver(
      (entries) => {
        if (entries.some((entry) => entry.isIntersecting)) {
          loadMoreRef.current();
        }
      },
      { rootMargin: "0px 0px 320px 0px" },
    );

    observer.observe(node);
    return () => observer.disconnect();
  }, [hasMore]);

  return (
    <form action="/compare" className={styles.resultsPanel} method="get">
      <div className={styles.panelHeader}>
        <div>
          <p className="kicker">Results</p>
          <h2 className={styles.panelTitle}>Filtered school list</h2>
          <p className={styles.listMeta}>
            {pagination ? `${pagination.total} schools matched · ${items.length} loaded` : "No data"}
          </p>
        </div>
        <button type="submit">Compare selected</button>
      </div>

      {error ? <div className="error-banner">{error}</div> : null}

      {items.length === 0 ? (
        <div className="empty-banner">No schools matched the current filters.</div>
      ) : (
        <>
          <div className={styles.resultsGrid}>
            {items.map((item) => (
              <article className={styles.resultCard} key={item.id}>
                <div className={styles.resultTop}>
                  <label className="pill compare-pill">
                    <input name="ids" type="checkbox" value={item.id} />
                    compare
                  </label>
                </div>
                <div>
                  <h3 className={styles.resultTitle}>{item.school_name}</h3>
                  {item.program_name && item.program_name !== item.school_name ? (
                    <p className={styles.resultProgram}>{item.program_name}</p>
                  ) : null}
                  <p className="muted">
                    {item.location}, {item.state}
                  </p>
                </div>
                <div className="meta-row">
                  <span className="pill">{item.degree_type}</span>
                  <span className="pill">{formatCost(item.total_cost_usd)}</span>
                  {formatGreLabel(item.gre_requirement_type) ? <span className="pill">{formatGreLabel(item.gre_requirement_type)}</span> : null}
                  {formatRollingLabel(item.rolling_status) ? <span className="pill">{formatRollingLabel(item.rolling_status)}</span> : null}
                  <span className={lifecyclePillClass(item.crna_lifecycle_status)}>
                    {lifecycleLabel(item.crna_lifecycle_status)}
                  </span>
                </div>
                <div className={styles.resultSignals}>
                  {formatDeadlineLabel(item) ? <span className={styles.signalBadge}>{formatDeadlineLabel(item)}</span> : null}
                  {formatIcuLabel(item.icu_years_min) ? <span className={styles.signalBadge}>{formatIcuLabel(item.icu_years_min)}</span> : null}
                  {item.gpa_min != null ? <span className={styles.signalBadge}>GPA {item.gpa_min}</span> : null}
                  {formatEnglishLabel(item.english_requirement_status) ? (
                    <span className={styles.signalBadge}>{formatEnglishLabel(item.english_requirement_status)}</span>
                  ) : null}
                  {item.prerequisite_count > 0 ? (
                    <span className={styles.signalBadge}>Prereqs {item.prerequisite_count}</span>
                  ) : null}
                </div>
                <p className={styles.resultLine}>
                  COA {item.accreditation_decision ?? "n/a"} · DLR {item.accreditation_dlr_date ?? "n/a"} · NRD{" "}
                  {item.accreditation_nrd_date ?? "n/a"}
                </p>
                {item.closure_effective_raw ? (
                  <p className={styles.resultLine}>Closing {item.closure_effective_date ?? item.closure_effective_raw}</p>
                ) : null}
                <div className={styles.resultActions}>
                  <Link className="linkish" href={`/schools/${item.id}`}>
                    View details
                  </Link>
                  {item.web_url ? (
                    <a className="linkish" href={item.web_url} rel="noreferrer" target="_blank">
                      Program site
                    </a>
                  ) : null}
                </div>
              </article>
            ))}
          </div>

          {hasMore ? (
            <div className={styles.loadMoreRow}>
              <div aria-hidden="true" ref={sentinelRef} style={{ width: 1, height: 1 }} />
              {error ? (
                <button disabled={isPending} onClick={() => loadMoreRef.current()} type="button">
                  {isPending ? "Loading..." : `Retry load ${pageSize} more`}
                </button>
              ) : (
                <p className={styles.listMeta}>{isPending ? `Loading ${pageSize} more...` : `Scroll to load ${pageSize} more`}</p>
              )}
            </div>
          ) : null}
        </>
      )}
    </form>
  );
}
