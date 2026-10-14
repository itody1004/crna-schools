"use client";

import Link from "next/link";

import type { ExplorerDatasetItem } from "@/shared/api";

import {
  detailBadges,
  formatCost,
  formatExamList,
  formatGre,
  formatNumberValue,
  formatRequirement,
} from "../_lib/display";
import styles from "../page.module.css";

type Props = {
  selectedRow: ExplorerDatasetItem | null;
};

export default function ExplorerDetailPane({ selectedRow }: Props) {
  return (
    <aside className={styles.detailPane}>
      <div className={styles.detailPaneHeader}>
        <p className="kicker">Selected row</p>
        <h3 className={styles.detailTitle}>{selectedRow?.school_name ?? "Select a school"}</h3>
      </div>

      {selectedRow ? (
        <div className={styles.detailBody}>
          <p className={styles.detailLine}>
            {selectedRow.location}, {selectedRow.state}
          </p>

          <div className={styles.badgeRow}>
            {detailBadges(selectedRow).map((badge) => (
              <span className={styles.badge} key={badge}>
                {badge}
              </span>
            ))}
          </div>

          <dl className={styles.detailStats}>
            <div>
              <dt>Degree</dt>
              <dd>{selectedRow.degree_type}</dd>
            </div>
            <div>
              <dt>Credits</dt>
              <dd>{formatNumberValue(selectedRow.credit_hours)}</dd>
            </div>
            <div>
              <dt>Duration</dt>
              <dd>{formatNumberValue(selectedRow.duration_months)}</dd>
            </div>
            <div>
              <dt>Start month</dt>
              <dd>{selectedRow.starting_month ?? "n/a"}</dd>
            </div>
            <div>
              <dt>Total cost</dt>
              <dd>{formatCost(selectedRow.total_cost_usd)}</dd>
            </div>
            <div>
              <dt>Open date</dt>
              <dd>{selectedRow.application_open_raw ?? "n/a"}</dd>
            </div>
            <div>
              <dt>Deadline</dt>
              <dd>{selectedRow.application_deadline_raw ?? "n/a"}</dd>
            </div>
            <div>
              <dt>Interview start</dt>
              <dd>{selectedRow.interview_start_date ?? "n/a"}</dd>
            </div>
            <div>
              <dt>Interview end</dt>
              <dd>{selectedRow.interview_end_date ?? "n/a"}</dd>
            </div>
            <div>
              <dt>Cohort start</dt>
              <dd>{selectedRow.cohort_start_date ?? "n/a"}</dd>
            </div>
            <div>
              <dt>Cohort term</dt>
              <dd>{selectedRow.cohort_start_term ?? "n/a"}</dd>
            </div>
            <div>
              <dt>COA</dt>
              <dd>{selectedRow.accreditation_decision ?? "n/a"}</dd>
            </div>
            <div>
              <dt>Last review</dt>
              <dd>{selectedRow.accreditation_dlr_date ?? "n/a"}</dd>
            </div>
            <div>
              <dt>Next review</dt>
              <dd>{selectedRow.accreditation_nrd_date ?? "n/a"}</dd>
            </div>
            <div>
              <dt>Closure date</dt>
              <dd>{selectedRow.closure_effective_date ?? "n/a"}</dd>
            </div>
            <div>
              <dt>GRE policy</dt>
              <dd>{formatGre(selectedRow.gre_requirement_type)}</dd>
            </div>
            <div>
              <dt>GRE total</dt>
              <dd>{formatNumberValue(selectedRow.gre_min_total)}</dd>
            </div>
            <div>
              <dt>GRE verbal</dt>
              <dd>{formatNumberValue(selectedRow.gre_min_verbal)}</dd>
            </div>
            <div>
              <dt>GRE quant</dt>
              <dd>{formatNumberValue(selectedRow.gre_min_quantitative)}</dd>
            </div>
            <div>
              <dt>GRE writing</dt>
              <dd>{formatNumberValue(selectedRow.gre_min_writing)}</dd>
            </div>
            <div>
              <dt>GRE valid years</dt>
              <dd>{formatNumberValue(selectedRow.gre_valid_within_years)}</dd>
            </div>
            <div>
              <dt>GPA min</dt>
              <dd>{formatNumberValue(selectedRow.gpa_min)}</dd>
            </div>
            <div>
              <dt>Science GPA</dt>
              <dd>{formatNumberValue(selectedRow.science_gpa_min)}</dd>
            </div>
            <div>
              <dt>ICU years</dt>
              <dd>{formatNumberValue(selectedRow.icu_years_min)}</dd>
            </div>
            <div>
              <dt>Shadowing</dt>
              <dd>{formatRequirement(selectedRow.shadowing_status)}</dd>
            </div>
            <div>
              <dt>Shadow hrs</dt>
              <dd>{formatNumberValue(selectedRow.shadowing_hours)}</dd>
            </div>
            <div>
              <dt>Recommendations</dt>
              <dd>{formatNumberValue(selectedRow.recommendation_count)}</dd>
            </div>
            <div>
              <dt>BLS</dt>
              <dd>{formatRequirement(selectedRow.bls_status)}</dd>
            </div>
            <div>
              <dt>ACLS</dt>
              <dd>{formatRequirement(selectedRow.acls_status)}</dd>
            </div>
            <div>
              <dt>PALS</dt>
              <dd>{formatRequirement(selectedRow.pals_status)}</dd>
            </div>
            <div>
              <dt>CCRN</dt>
              <dd>{formatRequirement(selectedRow.ccrn_status)}</dd>
            </div>
            <div>
              <dt>English exams</dt>
              <dd>{formatExamList(selectedRow.english_exam_keys)}</dd>
            </div>
            <div>
              <dt>Waiver note</dt>
              <dd>{selectedRow.english_has_waiver ? "Available" : "n/a"}</dd>
            </div>
            <div>
              <dt>Prereq rows</dt>
              <dd>{selectedRow.prerequisite_count}</dd>
            </div>
          </dl>

          {selectedRow.english_score_summary.length > 0 ? (
            <div>
              <p className="kicker">English score rows</p>
              <div className={styles.badgeRow}>
                {selectedRow.english_score_summary.map((summary) => (
                  <span className={styles.badge} key={summary}>
                    {summary}
                  </span>
                ))}
              </div>
            </div>
          ) : null}

          {selectedRow.prerequisite_summary.length > 0 ? (
            <div>
              <p className="kicker">Prerequisite rows</p>
              <div className={styles.badgeRow}>
                {selectedRow.prerequisite_summary.map((summary) => (
                  <span className={styles.badge} key={summary}>
                    {summary}
                  </span>
                ))}
              </div>
            </div>
          ) : null}

          <div className={styles.detailActions}>
            <Link className={styles.primaryLink} href={`/schools/${selectedRow.id}`}>
              Open school detail
            </Link>
          </div>
        </div>
      ) : (
        <p className={styles.emptyHint}>Click a row to inspect the school summary here.</p>
      )}
    </aside>
  );
}
