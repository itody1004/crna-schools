import Link from "next/link";

import { fetchSchoolDetail, type PrerequisiteRow, type SchoolDetailResponse } from "@/shared/api";

import { KeyValueList, MetricGrid, MetricSection, renderContactValue } from "./_components/detail-primitives";
import { buildContactItems, buildProgramLinks } from "./_lib/builders";
import {
  formatChoice,
  formatDate,
  formatMoney,
  formatNumber,
  formatPercent,
  formatRequirementLevel,
  formatReviewDate,
  formatText,
  formatYears,
  splitIntoParagraphs,
  type Metric,
} from "./_lib/format";
import styles from "./page.module.css";

function prerequisiteMeta(
  row: PrerequisiteRow,
  { includeRequirementLabel = true }: { includeRequirementLabel?: boolean } = {},
): string[] {
  const values: string[] = [];
  if (includeRequirementLabel && row.requirement_label) {
    values.push(row.requirement_label);
  }
  if (row.min_grade) {
    values.push(`Min grade ${row.min_grade}`);
  }
  if (row.min_credits != null) {
    values.push(`${formatNumber(row.min_credits)} credits`);
  }
  if (row.lab_required) {
    values.push("Lab required");
  }
  if (row.recency_note) {
    values.push(row.recency_note);
  }
  if (row.equivalency_note) {
    values.push(row.equivalency_note);
  }
  if (row.note) {
    values.push(row.note);
  }
  return values;
}

function prerequisiteTooltip(row: PrerequisiteRow): string | undefined {
  const parts = [row.tooltip_note, row.evidence_snippet].filter(Boolean);
  return parts.length > 0 ? parts.join("\n\n") : undefined;
}

function prerequisiteRuleLead(branchCount: number): string | null {
  if (branchCount > 1) {
    return "Choose one of these options.";
  }
  return null;
}

export default async function SchoolDetailPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;

  let data: SchoolDetailResponse | null = null;
  let error: string | null = null;

  try {
    data = await fetchSchoolDetail(id);
  } catch (err) {
    error = err instanceof Error ? err.message : "Failed to load school detail";
  }

  if (error || !data) {
    return (
      <section className="section-spacer">
        <Link className="linkish" href="/">
          Back to schools
        </Link>
        <div className="error-banner">{error ?? "School not found"}</div>
      </section>
    );
  }

  const primaryProgram = data.programs[0] ?? null;
  const primaryOption = primaryProgram?.degree_options[0] ?? null;
  const heroFacts: Metric[] = [
    { label: "Degree", value: formatText(primaryOption?.degree_awarded ?? primaryProgram?.degree_type ?? null) },
    {
      label: "Duration",
      value: primaryOption?.duration_months == null ? "n/a" : `${formatNumber(primaryOption.duration_months)} months`,
    },
    {
      label: "Start month",
      value: formatText(primaryOption?.start_month ?? primaryProgram?.starting_month ?? null),
    },
    {
      label: "Application deadline",
      value: formatText(primaryProgram?.application_deadline_raw ?? primaryOption?.application_deadline_month ?? null),
    },
    {
      label: "GPA target",
      value:
        primaryProgram?.gpa_min != null
          ? formatNumber(primaryProgram.gpa_min)
          : primaryOption?.suggested_gpa != null
            ? formatNumber(primaryOption.suggested_gpa)
            : "n/a",
    },
    {
      label: "ICU requirement",
      value:
        primaryProgram?.icu_years_min != null
          ? formatYears(primaryProgram.icu_years_min)
          : primaryOption?.critical_care_years_required != null
            ? formatYears(primaryOption.critical_care_years_required)
            : "n/a",
    },
  ];

  return (
    <section className={styles.shell}>
      <Link className="linkish" href="/">
        Back to schools
      </Link>

      <header className={styles.hero}>
        <div className={styles.heroMain}>
          <h1 className={styles.heroTitle}>{data.school.name}</h1>
          <p className={styles.heroCopy}>{data.school.location}, {data.school.state}</p>
          <div className={styles.heroActions}>
            {(primaryProgram ? buildProgramLinks(primaryProgram) : []).map((item) => (
              <a className={styles.heroAction} href={item.href} key={item.label} rel="noreferrer" target="_blank">
                {item.label}
              </a>
            ))}
          </div>
        </div>

        <div className={styles.heroFacts}>
          <MetricGrid className={styles.heroMetricGrid} items={heroFacts} />
        </div>
      </header>

      {data.programs.map((program, index) => {
        const contacts = buildContactItems(program);
        const links = buildProgramLinks(program);
        const highlightParagraphs = splitIntoParagraphs(program.program_highlights_raw);
        const overviewItems: Metric[] = [
          { label: "Lifecycle", value: formatText(program.crna_lifecycle_status) },
          { label: "Profile accreditation", value: formatText(program.profile_accreditation_status) },
          { label: "COA decision", value: formatText(program.decision) },
          {
            label: "Last review",
            value: formatReviewDate(program.profile_dlr_raw, program.profile_dlr_date, program.dlr_raw, program.dlr_date),
          },
          {
            label: "Next review",
            value: formatReviewDate(program.profile_nrd_raw, program.profile_nrd_date, program.nrd_raw, program.nrd_date),
          },
          { label: "Closure notice", value: formatDate(program.closure_effective_date) },
        ];
        const primaryTrack = program.degree_options[0] ?? null;
        const admissionsNote = formatText(primaryTrack?.other_admission_requirements_raw);
        const admissionsItems: Metric[] = [
          {
            label: "Degree required",
            value: formatText(primaryTrack?.degree_required_for_admission_raw),
          },
          {
            label: "GRE policy",
            value: formatRequirementLevel(program.gre_requirement_type),
          },
          { label: "GRE total min", value: formatNumber(program.gre_min_total) },
          { label: "GRE verbal", value: formatNumber(program.gre_min_verbal) },
          { label: "GRE quant", value: formatNumber(program.gre_min_quantitative) },
          { label: "GRE writing", value: formatNumber(program.gre_min_writing) },
          {
            label: "GRE valid years",
            value: program.gre_valid_within_years == null ? "n/a" : formatYears(program.gre_valid_within_years),
          },
          { label: "GPA min", value: formatNumber(program.gpa_min ?? primaryTrack?.suggested_gpa ?? null) },
          { label: "Science GPA", value: formatNumber(program.science_gpa_min ?? primaryTrack?.suggested_science_gpa ?? null) },
          { label: "ICU years", value: formatYears(program.icu_years_min ?? primaryTrack?.critical_care_years_required ?? null) },
          { label: "Shadowing", value: formatRequirementLevel(program.shadowing_status) },
          { label: "Shadowing hours", value: formatNumber(program.shadowing_hours) },
          { label: "Recommendations", value: formatNumber(program.recommendation_count) },
          { label: "BLS", value: formatRequirementLevel(program.bls_status) },
          { label: "ACLS", value: formatRequirementLevel(program.acls_status) },
          { label: "PALS", value: formatRequirementLevel(program.pals_status) },
          { label: "CCRN", value: formatRequirementLevel(program.ccrn_status) },
          {
            label: "Prereq coursework",
            value:
              program.has_prerequisite_coursework === false
                ? "No prerequisite coursework"
                : program.has_prerequisite_coursework === true
                  ? "Published"
                  : "unknown",
          },
        ];
        const processItems: Metric[] = [
          {
            label: "Applications / class",
            value: `${formatNumber(primaryTrack?.avg_qualified_applicants ?? null)} / ${formatNumber(primaryTrack?.avg_class_size ?? null)}`,
          },
          {
            label: "Application deadline",
            value: formatText(program.application_deadline_raw ?? primaryTrack?.application_deadline_month),
          },
          { label: "Rolling", value: formatText(program.rolling_status) },
        ];

        const showProgramTitle =
          data.programs.length > 1 ||
          Boolean(program.detail_program_name && program.detail_program_name !== data.school.name);
        const showProgramHeader = data.programs.length > 1 || showProgramTitle;
        const singleTrack = program.degree_options.length === 1 ? program.degree_options[0] : null;

        return (
          <article className={styles.programCard} key={program.id}>
            {showProgramHeader ? (
              <div className={styles.programHeader}>
                <div>
                  <p className="kicker">{data.programs.length > 1 ? `Program ${index + 1}` : "Current program"}</p>
                  {showProgramTitle ? (
                    <h2 className={styles.programTitle}>{program.detail_program_name ?? program.coa_program_name ?? "Program"}</h2>
                  ) : null}
                </div>
                {data.programs.length > 1 ? (
                  <div className={styles.programLinks}>
                    {links.map((item) => (
                      <a className="linkish" href={item.href} key={item.label} rel="noreferrer" target="_blank">
                        {item.label}
                      </a>
                    ))}
                  </div>
                ) : null}
              </div>
            ) : null}

            <MetricSection
              kicker="Overview"
              title="Program status and accreditation"
              items={overviewItems.filter((item) => item.label !== "Lifecycle")}
            />

            {program.program_highlights_raw ? (
              <section className={styles.sectionPanel}>
                <div className={styles.sectionHeader}>
                  <p className="kicker">Highlights</p>
                  <h3>What the program emphasizes</h3>
                </div>
                <div className={styles.proseColumn}>
                  {highlightParagraphs.map((paragraph, paragraphIndex) => (
                    <p className={styles.proseBlock} key={`${program.id}-highlight-${paragraphIndex}`}>
                      {paragraph}
                    </p>
                  ))}
                </div>
              </section>
            ) : null}

            <section className={styles.sectionPanel}>
              <div className={styles.sectionHeader}>
                <p className="kicker">Admissions</p>
                <h3>How entry requirements are framed</h3>
              </div>
              <div className={styles.admissionsGrid}>
                <div className={styles.subsectionPanel}>
                  <h4 className={styles.subsectionTitle}>Eligibility</h4>
                  <MetricGrid className={styles.compactMetricGrid} items={admissionsItems} />
                </div>
                <div className={styles.subsectionPanel}>
                  <h4 className={styles.subsectionTitle}>Application process</h4>
                  <MetricGrid className={styles.compactMetricGrid} items={processItems} />
                </div>
              </div>
              {admissionsNote !== "n/a" ? (
                <div className={styles.noteRail}>
                  <div className={styles.notePanelWide}>
                    <span>Admissions note</span>
                    <p>{admissionsNote}</p>
                  </div>
                </div>
              ) : null}
            </section>

            <section className={styles.sectionPanel}>
              <div className={styles.sectionHeader}>
                <p className="kicker">Prerequisites</p>
                <h3>Coursework rules and accepted alternatives</h3>
              </div>

              {program.has_prerequisite_coursework === false ? (
                <div className={styles.notePanelWide}>
                  <span>Policy</span>
                  <p>{program.prerequisite_policy_note ?? "No prerequisite coursework"}</p>
                </div>
              ) : program.prerequisite_rule_groups.length > 0 ? (
                <div className={styles.prerequisiteRuleGrid}>
                  {program.prerequisite_rule_groups.map((group) => (
                    <div className={styles.prerequisiteRuleCard} key={`${program.id}-rule-${group.rule_no}`}>
                      <div className={styles.prerequisiteRuleHeader}>
                        <span>{`Rule ${group.rule_no}`}</span>
                        <strong>{group.summary}</strong>
                        {prerequisiteRuleLead(group.branches.length) ? (
                          <p className={styles.prerequisiteRuleLead}>{prerequisiteRuleLead(group.branches.length)}</p>
                        ) : null}
                      </div>
                      <div className={styles.prerequisiteBranches}>
                        {group.branches.map((branch, branchIndex) => (
                          <div className={styles.prerequisiteBranchWrap} key={`${program.id}-rule-${group.rule_no}-branch-${branch.branch_no}`}>
                            {branchIndex > 0 ? <div className={styles.prerequisiteOrDivider}>OR</div> : null}
                            <div className={styles.prerequisiteBranchCard}>
                              <span className={styles.prerequisiteBranchLabel}>{`Option ${branch.branch_no}`}</span>
                              <div className={styles.prerequisitePillRow}>
                                {branch.rows.map((row) => (
                                  <div className={styles.prerequisitePill} key={`${program.id}-rule-${group.rule_no}-branch-${branch.branch_no}-row-${row.row_no}`}>
                                    <div className={styles.prerequisitePillHeader}>
                                      <strong title={prerequisiteTooltip(row)}>{row.display_label}</strong>
                                      {row.tooltip_note ? (
                                        <span className={styles.prerequisiteInfoDot} title={prerequisiteTooltip(row)}>
                                          i
                                        </span>
                                      ) : null}
                                    </div>
                                    <div className={styles.prerequisiteMetaRow}>
                                      {prerequisiteMeta(row, { includeRequirementLabel: group.branches.length <= 1 }).map((value) => (
                                        <span className={styles.prerequisiteMetaChip} key={`${program.id}-${group.rule_no}-${branch.branch_no}-${row.row_no}-${value}`}>
                                          {value}
                                        </span>
                                      ))}
                                    </div>
                                  </div>
                                ))}
                              </div>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className={styles.notePanelWide}>
                  <span>Status</span>
                  <p>{program.prerequisite_policy_note ?? "Current official source does not publish structured prerequisite coursework rules."}</p>
                </div>
              )}
            </section>

            <section className={styles.sectionPanel}>
              <div className={styles.sectionHeader}>
                <p className="kicker">Contacts</p>
                <h3>Who to contact and where the program sits</h3>
              </div>
              <div className={styles.contactGrid}>
                {contacts.map((item) => (
                  <div
                    className={[
                      styles.contactCard,
                      item.label === "Program administrator" ? styles.contactCardPrimary : "",
                      item.label === "Address" ? styles.contactCardWide : "",
                    ]
                      .filter(Boolean)
                      .join(" ")}
                    key={`${program.id}-${item.label}`}
                  >
                    <span>{item.label}</span>
                    {renderContactValue(item.label, item.value)}
                  </div>
                ))}
              </div>
            </section>

            <section className={styles.sectionPanel}>
              <div className={styles.sectionHeader}>
                <p className="kicker">{singleTrack ? "Degree track" : "Degree tracks"}</p>
                <h3>{singleTrack ? singleTrack.degree_option_title : "Curriculum, outcomes, and cost by track"}</h3>
              </div>
              <div className={styles.trackGrid}>
                {program.degree_options.length === 0 ? (
                  <div className={styles.trackCard}>
                    <p className={styles.emptyNote}>No degree option rows.</p>
                  </div>
                ) : (
                  program.degree_options.map((opt) => {
                    const curriculumItems: Metric[] = [
                      { label: "Degree awarded", value: formatText(opt.degree_awarded) },
                      { label: "Degree type", value: formatText(opt.degree_type_raw) },
                      { label: "Degree structure", value: formatText(opt.degree_structure) },
                      { label: "Program design", value: formatChoice(opt.program_design, opt.program_design_other) },
                      { label: "Academic unit", value: formatChoice(opt.academic_unit, opt.academic_unit_other) },
                      { label: "Full / part time", value: formatText(opt.full_time_part_time) },
                      {
                        label: "Duration",
                        value: opt.duration_months == null ? "n/a" : `${formatNumber(opt.duration_months)} months`,
                      },
                      { label: "Start / end", value: `${formatText(opt.start_month)} / ${formatText(opt.end_month)}` },
                      { label: "Credit hours", value: formatNumber(opt.credit_hours) },
                      { label: "Distance education", value: formatText(opt.distance_education_status) },
                    ];
                    const outcomesItems: Metric[] = [
                      { label: "In-state tuition", value: formatMoney(opt.tuition_in_state_usd) },
                      { label: "Out-of-state tuition", value: formatMoney(opt.tuition_out_state_usd) },
                      { label: "Other fees", value: formatMoney(opt.other_fees_usd) },
                      { label: "Attrition", value: formatPercent(opt.attrition_rate_pct) },
                      { label: "Cert pass", value: formatPercent(opt.cert_pass_rate_pct) },
                      { label: "Employment", value: formatPercent(opt.employment_rate_pct) },
                      { label: "Clinical sites", value: formatNumber(opt.total_clinical_sites) },
                      { label: "Average cases", value: formatNumber(opt.avg_cases) },
                      { label: "Anesthesia hours", value: formatNumber(opt.avg_anesthesia_hours) },
                    ];
                    const trackNotes: Metric[] = [
                      { label: "Clinical sites summary", value: formatText(opt.clinical_sites_summary_raw) },
                      { label: "Fees note", value: formatText(opt.other_fees_description_raw) },
                      { label: "Didactic methods", value: formatText(opt.didactic_methods_raw) },
                      { label: "Comments", value: formatText(opt.comments_raw) },
                    ];

                    return (
                      <div className={styles.trackCard} key={`${program.id}-${opt.degree_option_key}`}>
                        {singleTrack ? null : (
                          <div className={styles.trackHeader}>
                            <h4>{opt.degree_option_title}</h4>
                          </div>
                        )}

                        <div className={styles.trackSections}>
                          <div className={styles.trackBlock}>
                            <h5 className={styles.trackBlockTitle}>Curriculum</h5>
                            <KeyValueList items={curriculumItems} />
                          </div>
                          <div className={styles.trackBlock}>
                            <h5 className={styles.trackBlockTitle}>Outcomes</h5>
                            <KeyValueList items={outcomesItems} />
                          </div>
                        </div>

                        <div className={styles.trackBlock}>
                          <h5 className={styles.trackBlockTitle}>Track notes</h5>
                          <KeyValueList items={trackNotes} />
                        </div>
                      </div>
                    );
                  })
                )}
              </div>
            </section>
          </article>
        );
      })}
    </section>
  );
}
