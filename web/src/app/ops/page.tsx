import { fetchOpsSummary } from "@/shared/api";

import styles from "./page.module.css";

function formatDateTime(value: string | null): string {
  if (!value) {
    return "n/a";
  }
  const parsed = new Date(value);
  if (Number.isNaN(parsed.getTime())) {
    return value;
  }
  return parsed.toLocaleString("en-US", { dateStyle: "medium", timeStyle: "short" });
}

export default async function OpsPage() {
  let data = null;
  let error: string | null = null;

  try {
    data = await fetchOpsSummary();
  } catch (err) {
    error = err instanceof Error ? err.message : "Failed to load ops summary";
  }

  if (error || !data) {
    return (
      <section className={styles.shell}>
        <div className="error-banner">{error ?? "Ops summary unavailable"}</div>
      </section>
    );
  }

  return (
    <section className={styles.shell}>
      <div className={styles.hero}>
        <div>
          <p className="kicker">Internal ops</p>
          <h1 className={styles.title}>Sync health and data quality</h1>
          <p className={styles.copy}>
            This page is for internal verification. It shows whether raw-source sync is healthy and which data gaps
            still need manual review.
          </p>
        </div>
        <div className={styles.statusBlock}>
          <span className={data.reviews.open_total === 0 ? styles.good : styles.alert}>
            {data.reviews.open_total === 0 ? "queue clear" : "review needed"}
          </span>
          <strong>{formatDateTime(data.sources.school_search_latest_fetched_at ?? data.sources.coa_latest_fetched_at)}</strong>
        </div>
      </div>

      <div className={styles.metrics}>
        <div className={styles.metricCard}>
          <span>Open reviews</span>
          <strong>{data.reviews.open_total}</strong>
        </div>
        <div className={styles.metricCard}>
          <span>Resolved reviews</span>
          <strong>{data.reviews.resolved_total}</strong>
        </div>
        <div className={styles.metricCard}>
          <span>Geo ready</span>
          <strong>{data.geo.geocoded_schools}</strong>
        </div>
        <div className={styles.metricCard}>
          <span>Missing address</span>
          <strong>{data.profiles.programs_missing_detail_address}</strong>
        </div>
      </div>

      <div className={styles.grid}>
        <section className={styles.panel}>
          <p className="kicker">Source freshness</p>
          <div className={styles.list}>
            <div><span>School Search rows</span><strong>{data.sources.school_search_rows}</strong></div>
            <div><span>School Search latest</span><strong>{formatDateTime(data.sources.school_search_latest_fetched_at)}</strong></div>
            <div><span>COA rows</span><strong>{data.sources.coa_rows}</strong></div>
            <div><span>COA latest</span><strong>{formatDateTime(data.sources.coa_latest_fetched_at)}</strong></div>
            <div><span>Site data pages</span><strong>{data.sources.site_data_page_rows}</strong></div>
            <div><span>Verified site rows</span><strong>{data.sources.site_data_verified_rows}</strong></div>
            <div><span>Needs browser</span><strong>{data.sources.site_data_needs_browser_profiles}</strong></div>
            <div><span>Site data latest</span><strong>{formatDateTime(data.sources.site_data_latest_fetched_at)}</strong></div>
          </div>
        </section>

        <section className={styles.panel}>
          <p className="kicker">Lifecycle</p>
          <div className={styles.list}>
            <div><span>Active</span><strong>{data.lifecycle_counts.active ?? 0}</strong></div>
            <div><span>Closing</span><strong>{data.lifecycle_counts.closing_announced ?? 0}</strong></div>
            <div><span>Inactive override</span><strong>{data.lifecycle_counts.inactive ?? 0}</strong></div>
            <div><span>Review queue</span><strong>{data.reviews.open_total}</strong></div>
          </div>
        </section>

        <section className={styles.panel}>
          <p className="kicker">Coordinate coverage</p>
          <div className={styles.list}>
            <div><span>Total schools</span><strong>{data.geo.total_schools}</strong></div>
            <div><span>Geocoded</span><strong>{data.geo.geocoded_schools}</strong></div>
            <div><span>Missing geocode</span><strong>{data.geo.missing_geocode_schools}</strong></div>
            <div><span>Profiled programs</span><strong>{data.profiles.profiled_programs}</strong></div>
          </div>
        </section>

        <section className={styles.panel}>
          <p className="kicker">Storage layout</p>
          <div className={styles.list}>
            <div><span>Catalog rows</span><strong>{data.storage.school_programs}</strong></div>
            <div><span>School Search current</span><strong>{data.storage.school_search_current}</strong></div>
            <div><span>School Search snapshots</span><strong>{data.storage.school_search_snapshots}</strong></div>
            <div><span>COA current</span><strong>{data.storage.coa_current}</strong></div>
            <div><span>COA snapshots</span><strong>{data.storage.coa_snapshots}</strong></div>
            <div><span>Program aliases</span><strong>{data.storage.program_aliases}</strong></div>
            <div><span>Site data programs</span><strong>{data.storage.site_data_programs}</strong></div>
            <div><span>Site data pages</span><strong>{data.storage.site_data_pages_current}</strong></div>
            <div><span>Site data snapshots</span><strong>{data.storage.site_data_page_snapshots}</strong></div>
            <div><span>Certification rows</span><strong>{data.storage.site_detail_certifications}</strong></div>
            <div><span>English score rows</span><strong>{data.storage.site_detail_english_scores}</strong></div>
            <div><span>Prerequisite rows</span><strong>{data.storage.site_detail_prerequisites}</strong></div>
            <div><span>Prerequisite v2 rows</span><strong>{data.storage.site_detail_prerequisites_v2}</strong></div>
            <div><span>Cost rows</span><strong>{data.storage.site_detail_cost_items}</strong></div>
            <div><span>Review queue rows</span><strong>{data.storage.match_review_queue}</strong></div>
          </div>
        </section>

        <section className={styles.panel}>
          <p className="kicker">Prerequisite v2</p>
          <div className={styles.list}>
            <div><span>Programs in v2</span><strong>{data.prerequisite_v2.programs}</strong></div>
            <div><span>Policy-only programs</span><strong>{data.prerequisite_v2.policy_false_programs}</strong></div>
            <div><span>Legacy-only remaining</span><strong>{data.prerequisite_v2.legacy_only_programs}</strong></div>
            <div><span>Dangling refs</span><strong>{data.prerequisite_v2.dangling_ref_rows}</strong></div>
            <div><span>Invalid combined rows</span><strong>{data.prerequisite_v2.invalid_combined_subject_rows}</strong></div>
          </div>
        </section>

        <section className={`${styles.panel} ${styles.fullWidth}`}>
          <p className="kicker">Manual review queue</p>
          {data.reviews.recent.length === 0 ? (
            <p className={styles.emptyNote}>No open review rows.</p>
          ) : (
            <div className={styles.reviewList}>
              {data.reviews.recent.map((item) => (
                <div className={styles.reviewRow} key={`${item.coa_program_name}-${item.updated_at}`}>
                  <div>
                    <strong>{item.coa_program_name}</strong>
                    <span>{item.state_code || "NA"} · {formatDateTime(item.updated_at)}</span>
                  </div>
                  <p>{item.note ?? "manual review required"}</p>
                </div>
              ))}
            </div>
          )}
        </section>
      </div>
    </section>
  );
}
