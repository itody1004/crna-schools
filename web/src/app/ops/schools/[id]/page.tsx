import Link from "next/link";

import { fetchSchoolDetail, type SchoolDetailResponse } from "@/shared/api";

import styles from "./page.module.css";

function formatDate(value: string | null): string {
  if (!value) {
    return "n/a";
  }
  const parsed = new Date(value);
  if (Number.isNaN(parsed.getTime())) {
    return value;
  }
  return parsed.toLocaleDateString("en-US", { dateStyle: "medium" });
}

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

function formatText(value: string | null | undefined): string {
  if (!value) {
    return "n/a";
  }
  const trimmed = value.replace(/[\u200b\u200f\ufeff]/g, " ").trim();
  return trimmed || "n/a";
}

function formatReviewDate(
  primaryRaw: string | null | undefined,
  primaryDate: string | null | undefined,
  fallbackRaw: string | null | undefined,
  fallbackDate: string | null | undefined,
): string {
  const primaryText = formatText(primaryRaw);
  if (primaryText !== "n/a") {
    return primaryText;
  }
  const fallbackText = formatText(fallbackRaw);
  if (fallbackText !== "n/a") {
    return fallbackText;
  }
  return formatDate(primaryDate ?? fallbackDate ?? null);
}

function formatCoordinate(value: number | string | null): string {
  if (value == null) {
    return "n/a";
  }
  const numeric = typeof value === "number" ? value : Number.parseFloat(value);
  return Number.isFinite(numeric) ? numeric.toFixed(4) : "n/a";
}

function formatUrlLabel(value: string | null): string {
  if (!value) {
    return "n/a";
  }
  try {
    const parsed = new URL(value);
    const path = parsed.pathname.length > 28 ? `${parsed.pathname.slice(0, 28)}...` : parsed.pathname;
    return `${parsed.hostname}${path}`;
  } catch {
    return value.length > 44 ? `${value.slice(0, 44)}...` : value;
  }
}

function buildSourceTextCards(program: SchoolDetailResponse["programs"][number]): Array<{ label: string; value: string }> {
  const primaryTrack = program.degree_options[0] ?? null;
  const cards = [
    { label: "Admissions note raw", value: formatText(primaryTrack?.other_admission_requirements_raw) },
    { label: "Program highlights raw", value: formatText(program.program_highlights_raw) },
    { label: "Clinical sites summary raw", value: formatText(primaryTrack?.clinical_sites_summary_raw) },
    { label: "Other fees note raw", value: formatText(primaryTrack?.other_fees_description_raw) },
    { label: "Comments raw", value: formatText(primaryTrack?.comments_raw) },
  ];
  return cards.filter((item) => item.value !== "n/a");
}

function buildLinks(
  schoolId: string,
  program: SchoolDetailResponse["programs"][number],
): Array<{ label: string; href: string }> {
  const items = [
    { label: "Public page", href: `/schools/${schoolId}` },
    { label: "Program site", href: program.detail_website_url ?? program.web_url ?? "" },
    { label: "COA table", href: program.source_table_url ?? "" },
    { label: "Decision PDF", href: program.decision_pdf_url ?? "" },
  ];
  return items.filter((item): item is { label: string; href: string } => Boolean(item.href));
}

export default async function OpsSchoolDetailPage({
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
    error = err instanceof Error ? err.message : "Failed to load internal school detail";
  }

  if (error || !data) {
    return (
      <section className={styles.shell}>
        <Link className="linkish" href="/ops">
          Back to ops
        </Link>
        <div className="error-banner">{error ?? "School detail unavailable"}</div>
      </section>
    );
  }

  return (
    <section className={styles.shell}>
      <div className={styles.navRow}>
        <Link className="linkish" href="/ops">
          Back to ops
        </Link>
        <Link className="linkish" href={`/schools/${data.school.id}`}>
          Open public school page
        </Link>
      </div>

      <header className={styles.hero}>
        <div>
          <p className="kicker">Internal ops</p>
          <h1 className={styles.title}>{data.school.name}</h1>
          <p className={styles.copy}>
            Pre-auth internal route for school-level sync metadata. This is where operator-only detail can live once
            session/role checks are added.
          </p>
        </div>
        <span className={styles.badge}>Internal only</span>
      </header>

      <div className={styles.grid}>
        {data.programs.map((program, index) => {
          const links = buildLinks(data.school.id, program);
          const primaryTrack = program.degree_options[0] ?? null;
          const sourceTextCards = buildSourceTextCards(program);
          return (
            <section className={styles.panel} key={program.id}>
              <div className={styles.panelHeader}>
                <div>
                  <p className="kicker">{data.programs.length > 1 ? `Program ${index + 1}` : "Program"}</p>
                  <h2>{program.detail_program_name ?? program.coa_program_name ?? "Program"}</h2>
                </div>
                <div className={styles.linkRow}>
                  {links.map((link) =>
                    link.href.startsWith("/") ? (
                      <Link className="linkish" href={link.href} key={link.label}>
                        {link.label}
                      </Link>
                    ) : (
                      <a className="linkish" href={link.href} key={link.label} rel="noreferrer" target="_blank">
                        {link.label}
                      </a>
                    ),
                  )}
                </div>
              </div>

              <dl className={styles.list}>
                <div><dt>School Search ID</dt><dd>{formatText(program.school_search_id)}</dd></div>
                <div><dt>Lifecycle</dt><dd>{formatText(program.crna_lifecycle_status)}</dd></div>
                <div><dt>Status reason</dt><dd>{formatText(program.status_reason)}</dd></div>
                <div><dt>Last verified</dt><dd>{formatDateTime(program.last_verified_at)}</dd></div>
                <div><dt>Profile accreditation</dt><dd>{formatText(program.profile_accreditation_status)}</dd></div>
                <div><dt>COA decision</dt><dd>{formatText(program.decision)}</dd></div>
                <div><dt>Last review</dt><dd>{formatReviewDate(program.profile_dlr_raw, program.profile_dlr_date, program.dlr_raw, program.dlr_date)}</dd></div>
                <div><dt>Next review</dt><dd>{formatReviewDate(program.profile_nrd_raw, program.profile_nrd_date, program.nrd_raw, program.nrd_date)}</dd></div>
                <div><dt>Closure notice</dt><dd>{formatDate(program.closure_effective_date)}</dd></div>
                <div><dt>Geo coordinates</dt><dd>{`${formatCoordinate(data.school.latitude)}, ${formatCoordinate(data.school.longitude)}`}</dd></div>
                <div><dt>Geo confidence</dt><dd>{formatText(data.school.geo_confidence)}</dd></div>
                <div><dt>Source URL</dt><dd>{formatUrlLabel(program.web_url)}</dd></div>
                <div><dt>Program site URL</dt><dd>{formatUrlLabel(program.detail_website_url ?? program.web_url)}</dd></div>
                <div><dt>Address raw</dt><dd>{formatText(program.detail_address_raw)}</dd></div>
                <div><dt>Program admin</dt><dd>{formatText(program.program_administrator_raw)}</dd></div>
                <div><dt>Track count</dt><dd>{String(program.degree_options.length)}</dd></div>
                <div><dt>Primary track start</dt><dd>{formatText(primaryTrack?.start_month)}</dd></div>
                <div><dt>Primary track deadline</dt><dd>{formatText(program.application_deadline_raw ?? primaryTrack?.application_deadline_month)}</dd></div>
              </dl>

              {sourceTextCards.length > 0 ? (
                <div className={styles.noteSection}>
                  <p className="kicker">Current source text</p>
                  <div className={styles.noteStack}>
                    {sourceTextCards.map((card) => (
                      <div className={styles.noteCard} key={card.label}>
                        <dt>{card.label}</dt>
                        <dd>{card.value}</dd>
                      </div>
                    ))}
                  </div>
                </div>
              ) : null}
            </section>
          );
        })}
      </div>
    </section>
  );
}
