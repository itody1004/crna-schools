import type { ExplorerDatasetItem, ExplorerFacetGroup } from "@/shared/api";
import type { ExplorerFilterState } from "./search-state";

const MISSING_FACET_VALUE = "__missing__";
const PREREQUISITE_NOT_LISTED = "not_listed";

const FACET_DEFINITIONS = [
  { key: "states", label: "States", optionKind: "single" },
  { key: "degrees", label: "Degrees", optionKind: "single" },
  { key: "gre_requirements", label: "GRE", optionKind: "single" },
  { key: "shadowing_requirements", label: "Shadowing", optionKind: "single" },
  { key: "bls_statuses", label: "BLS", optionKind: "single" },
  { key: "acls_statuses", label: "ACLS", optionKind: "single" },
  { key: "pals_statuses", label: "PALS", optionKind: "single" },
  { key: "ccrn_statuses", label: "CCRN", optionKind: "single" },
  { key: "english_waiver_statuses", label: "Waiver", optionKind: "single" },
  { key: "accreditation_decisions", label: "COA decision", optionKind: "single" },
  { key: "lifecycles", label: "Lifecycle", optionKind: "single" },
  { key: "rolling_statuses", label: "Admissions style", optionKind: "single" },
  { key: "english_policies", label: "English policy", optionKind: "single" },
  { key: "english_exams", label: "English exams", optionKind: "multi" },
  { key: "prerequisite_subjects", label: "Prerequisites", optionKind: "multi" },
  { key: "prerequisite_statuses", label: "Prerequisite level", optionKind: "multi" },
] as const;

const GRE_LABELS: Record<string, string> = {
  required: "Required",
  conditional: "Conditional",
  preferred: "Preferred",
  not_required: "Not required",
  unknown: "Unknown",
};

const LIFECYCLE_LABELS: Record<string, string> = {
  active: "Active",
  closing_announced: "Closing announced",
  inactive: "Inactive",
};

const ROLLING_LABELS: Record<string, string> = {
  rolling: "Rolling admissions",
  dated: "Fixed deadline",
  unknown: "Unknown",
};

const ENGLISH_POLICY_LABELS: Record<string, string> = {
  required: "Required",
  conditional: "Conditional",
  preferred: "Preferred",
  not_required: "Not required",
  unknown: "Unknown",
};

const WAIVER_LABELS: Record<string, string> = {
  available: "Waiver available",
  not_available: "No waiver",
  unknown: "Unknown",
};

const REQUIREMENT_LABELS: Record<string, string> = {
  required: "Required",
  conditional: "Conditional",
  preferred: "Preferred",
  not_required: "Not required",
  unknown: "Unknown",
};

const ENGLISH_EXAM_LABELS: Record<string, string> = {
  toefl_ibt: "TOEFL iBT",
  toefl_cbt: "TOEFL CBT",
  toefl_pbt: "TOEFL PBT",
  ielts: "IELTS",
  duolingo: "Duolingo",
  pte: "PTE",
  itep: "iTEP",
  other: "Other",
  [MISSING_FACET_VALUE]: "No detailed exam rows",
};

const PREREQUISITE_LABELS: Record<string, string> = {
  statistics: "Statistics",
  general_chemistry: "General chemistry",
  inorganic_chemistry: "Inorganic chemistry",
  organic_chemistry: "Organic chemistry",
  biochemistry: "Biochemistry",
  biology: "Biology",
  anatomy: "Anatomy",
  physiology: "Physiology",
  microbiology: "Microbiology",
  pathophysiology: "Pathophysiology",
  pharmacology: "Pharmacology",
  physics: "Physics",
  health_assessment: "Health assessment",
  research: "Research",
  writing: "Writing",
  social_science: "Social science",
  upper_level_science_math: "Upper-level science / math",
  other: "Other",
  [MISSING_FACET_VALUE]: "No detailed prerequisite rows",
};

const PREREQUISITE_STATUS_LABELS: Record<string, string> = {
  required: "Required",
  recommended: "Recommended",
  optional: "Optional",
  not_required: "Not required",
  no_coursework: "No prerequisite coursework",
  unknown: "Unknown",
  [MISSING_FACET_VALUE]: "No detailed prerequisite rows",
};

function normalizeValue(value: unknown): string {
  const normalized = String(value ?? "").trim().toLowerCase();
  return normalized || "unknown";
}

function normalizeQuery(rawQuery: string): string {
  return rawQuery
    .trim()
    .toLowerCase()
    .split(/\s+/)
    .filter(Boolean)
    .join(" ");
}

function waiverStatusValue(item: ExplorerDatasetItem): string {
  return item.english_has_waiver ? "available" : "not_available";
}

function dateKey(value: string | null | undefined): string | null {
  if (!value) {
    return null;
  }
  return value.slice(0, 10);
}

function candidateTexts(item: ExplorerDatasetItem): string[] {
  const values = [
    item.school_name,
    item.program_name ?? "",
    item.location,
    item.state,
    ...item.aliases,
  ];
  return values.filter((value, index, all) => Boolean(value) && all.indexOf(value) === index);
}

function matchesSearchQuery(item: ExplorerDatasetItem, rawQuery: string): boolean {
  const normalizedQuery = normalizeQuery(rawQuery);
  if (!normalizedQuery) {
    return true;
  }
  const searchText = item.search_text || normalizeQuery(candidateTexts(item).join(" "));
  if (searchText.includes(normalizedQuery)) {
    return true;
  }
  return normalizedQuery.split(" ").every((token) => searchText.includes(token));
}

function suggestionScore(item: ExplorerDatasetItem, rawQuery: string): [number, number, string] | null {
  const normalizedQuery = normalizeQuery(rawQuery);
  if (!normalizedQuery) {
    return null;
  }
  const tokens = normalizedQuery.split(" ");
  const candidates = candidateTexts(item);
  let bestScore: [number, number, string] | null = null;

  candidates.forEach((candidate, index) => {
    const normalizedCandidate = normalizeQuery(candidate);
    if (!normalizedCandidate) {
      return;
    }
    let score: [number, number, string] | null = null;
    if (normalizedCandidate === normalizedQuery) {
      score = [0, index, normalizedCandidate];
    } else if (normalizedCandidate.startsWith(normalizedQuery)) {
      score = [1, index, normalizedCandidate];
    } else if (tokens.every((token) => normalizedCandidate.includes(token))) {
      score = [2, index, normalizedCandidate];
    }
    if (score && (!bestScore || compareTuple(score, bestScore) < 0)) {
      bestScore = score;
    }
  });

  if (bestScore) {
    return bestScore;
  }

  const combined = normalizeQuery(candidates.join(" "));
  if (combined && tokens.every((token) => combined.includes(token))) {
    return [3, 99, item.school_name.toLowerCase()];
  }
  return null;
}

function compareTuple(a: [number, number, string], b: [number, number, string]): number {
  if (a[0] !== b[0]) {
    return a[0] - b[0];
  }
  if (a[1] !== b[1]) {
    return a[1] - b[1];
  }
  return a[2].localeCompare(b[2]);
}

function englishExamValues(item: ExplorerDatasetItem): Set<string> {
  const values = new Set(item.english_exam_keys.map((value) => value.toLowerCase()).filter(Boolean));
  if (values.size === 0) {
    values.add(MISSING_FACET_VALUE);
  }
  return values;
}

function prerequisiteValues(item: ExplorerDatasetItem): Set<string> {
  const values = new Set(item.prerequisite_subject_keys.map((value) => value.toLowerCase()).filter(Boolean));
  if (values.size === 0) {
    values.add(MISSING_FACET_VALUE);
  }
  return values;
}

function prerequisiteStatusValues(item: ExplorerDatasetItem): Set<string> {
  const values = new Set(item.prerequisite_status_values.map((value) => value.toLowerCase()).filter(Boolean));
  if (values.size === 0) {
    values.add(MISSING_FACET_VALUE);
  }
  return values;
}

function prerequisiteStatusesForSubject(item: ExplorerDatasetItem, subjectKey: string): Set<string> {
  const statuses = new Set(
    (item.prerequisite_status_by_subject[subjectKey] ?? [])
      .map((value) => value.toLowerCase())
      .filter(Boolean),
  );
  if (statuses.size === 0) {
    statuses.add(PREREQUISITE_NOT_LISTED);
  }
  return statuses;
}

function matchesNumericMax(value: number | null | undefined, rawLimit: string): boolean {
  if (!rawLimit.trim()) {
    return true;
  }
  const limit = Number.parseFloat(rawLimit);
  if (!Number.isFinite(limit)) {
    return true;
  }
  return value != null && value <= limit;
}

function matchesNumericMin(value: number | null | undefined, rawLimit: string): boolean {
  if (!rawLimit.trim()) {
    return true;
  }
  const limit = Number.parseFloat(rawLimit);
  if (!Number.isFinite(limit)) {
    return true;
  }
  return value != null && value >= limit;
}

function matchesDateOnOrBefore(value: string | null | undefined, rawLimit: string): boolean {
  const limit = rawLimit.trim();
  if (!limit) {
    return true;
  }
  const normalized = dateKey(value);
  if (!normalized) {
    return false;
  }
  return normalized <= limit;
}

function matchesDateOnOrAfter(value: string | null | undefined, rawLimit: string): boolean {
  const limit = rawLimit.trim();
  if (!limit) {
    return true;
  }
  const normalized = dateKey(value);
  if (!normalized) {
    return false;
  }
  return normalized >= limit;
}

function examSatisfiesScoreLimits(item: ExplorerDatasetItem, examKey: string, filters: ExplorerFilterState): boolean {
  const limits: Record<string, string> = {
    overall: filters.englishMaxOverall,
    speaking: filters.englishMaxSpeaking,
    writing: filters.englishMaxWriting,
    reading: filters.englishMaxReading,
    listening: filters.englishMaxListening,
  };

  for (const [metric, rawLimit] of Object.entries(limits)) {
    if (!rawLimit.trim()) {
      continue;
    }
    const limit = Number.parseFloat(rawLimit);
    if (!Number.isFinite(limit)) {
      continue;
    }
    const source =
      metric === "overall"
        ? item.english_overall_scores
        : item.english_section_scores[metric] ?? {};
    const value = source?.[examKey];
    if (value === undefined || value === null || value > limit) {
      return false;
    }
  }
  return true;
}

function matchesEnglishScoreFilters(item: ExplorerDatasetItem, filters: ExplorerFilterState): boolean {
  const hasAnyLimit = [
    filters.englishMaxOverall,
    filters.englishMaxSpeaking,
    filters.englishMaxWriting,
    filters.englishMaxReading,
    filters.englishMaxListening,
  ].some((value) => value.trim());

  if (!hasAnyLimit) {
    return true;
  }

  const availableExams = new Set([
    ...Object.keys(item.english_overall_scores),
    ...Object.values(item.english_section_scores).flatMap((value) => Object.keys(value ?? {})),
  ]);

  const candidateExams = (filters.englishExams.length > 0 ? filters.englishExams : Array.from(availableExams))
    .map((value) => value.toLowerCase())
    .filter((value) => value !== MISSING_FACET_VALUE);

  return candidateExams.some((examKey) => examSatisfiesScoreLimits(item, examKey, filters));
}

function matchesPrerequisiteSubjectFilters(item: ExplorerDatasetItem, filters: ExplorerFilterState): boolean {
  const subjectMap = Object.fromEntries(
    Object.entries(item.prerequisite_status_by_subject).map(([key, values]) => [
      key.toLowerCase(),
      new Set(values.map((value) => value.toLowerCase())),
    ]),
  );

  const selectedStatuses = new Set(filters.prerequisiteStatuses.map((value) => value.toLowerCase()));
  const results = filters.prerequisiteSubjects.map((subjectKey) => {
    const statuses = subjectMap[subjectKey.toLowerCase()] ?? new Set<string>();
    if (selectedStatuses.size > 0) {
      return Array.from(statuses).some((value) => selectedStatuses.has(value));
    }
    return statuses.size > 0;
  });

  if (results.length === 0) {
    return true;
  }
  return filters.prerequisiteMode === "all" ? results.every(Boolean) : results.some(Boolean);
}

function matchesPrerequisiteColumnFilters(item: ExplorerDatasetItem, filters: ExplorerFilterState): boolean {
  const entries = Object.entries(filters.prerequisiteSubjectFilters).filter(([, values]) => values.length > 0);
  if (entries.length === 0) {
    return true;
  }

  return entries.every(([subjectKey, selectedStatuses]) => {
    const statuses = prerequisiteStatusesForSubject(item, subjectKey);
    return selectedStatuses.some((value) => statuses.has(value.toLowerCase()));
  });
}

function matchesFilters(
  item: ExplorerDatasetItem,
  filters: ExplorerFilterState,
  skip: Set<string> = new Set(),
): boolean {
  if (!skip.has("q") && filters.q.trim() && !matchesSearchQuery(item, filters.q)) {
    return false;
  }
  if (!skip.has("city") && filters.cityQuery.trim()) {
    const city = normalizeQuery(item.location);
    const cityQuery = normalizeQuery(filters.cityQuery);
    if (!city.includes(cityQuery)) {
      return false;
    }
  }
  if (filters.startMonthQuery.trim()) {
    const month = normalizeQuery(item.starting_month ?? "");
    const query = normalizeQuery(filters.startMonthQuery);
    if (!month.includes(query)) {
      return false;
    }
  }
  if (filters.cohortTermQuery.trim()) {
    const term = normalizeQuery(item.cohort_start_term ?? "");
    const query = normalizeQuery(filters.cohortTermQuery);
    if (!term.includes(query)) {
      return false;
    }
  }
  if (!skip.has("states") && filters.states.length > 0 && !filters.states.includes(String(item.state || "").toUpperCase())) {
    return false;
  }
  if (!skip.has("degrees") && filters.degrees.length > 0 && !filters.degrees.includes(String(item.degree_type || ""))) {
    return false;
  }
  if (
    !skip.has("gre_requirements") &&
    filters.greRequirements.length > 0 &&
    !filters.greRequirements.includes(normalizeValue(item.gre_requirement_type))
  ) {
    return false;
  }
  if (
    !skip.has("shadowing_requirements") &&
    filters.shadowingRequirements.length > 0 &&
    !filters.shadowingRequirements.includes(normalizeValue(item.shadowing_status))
  ) {
    return false;
  }
  if (
    !skip.has("bls_statuses") &&
    filters.blsStatuses.length > 0 &&
    !filters.blsStatuses.includes(normalizeValue(item.bls_status))
  ) {
    return false;
  }
  if (
    !skip.has("acls_statuses") &&
    filters.aclsStatuses.length > 0 &&
    !filters.aclsStatuses.includes(normalizeValue(item.acls_status))
  ) {
    return false;
  }
  if (
    !skip.has("pals_statuses") &&
    filters.palsStatuses.length > 0 &&
    !filters.palsStatuses.includes(normalizeValue(item.pals_status))
  ) {
    return false;
  }
  if (
    !skip.has("ccrn_statuses") &&
    filters.ccrnStatuses.length > 0 &&
    !filters.ccrnStatuses.includes(normalizeValue(item.ccrn_status))
  ) {
    return false;
  }
  if (
    !skip.has("english_waiver_statuses") &&
    filters.englishWaiverStatuses.length > 0 &&
    !filters.englishWaiverStatuses.includes(waiverStatusValue(item))
  ) {
    return false;
  }
  if (
    !skip.has("accreditation_decisions") &&
    filters.accreditationDecisions.length > 0 &&
    !filters.accreditationDecisions.includes(normalizeValue(item.accreditation_decision))
  ) {
    return false;
  }
  if (
    !skip.has("lifecycles") &&
    filters.lifecycles.length > 0 &&
    !filters.lifecycles.includes(String(item.crna_lifecycle_status || ""))
  ) {
    return false;
  }
  if (
    !skip.has("rolling_statuses") &&
    filters.rollingStatuses.length > 0 &&
    !filters.rollingStatuses.includes(normalizeValue(item.rolling_status))
  ) {
    return false;
  }
  if (
    !skip.has("english_policies") &&
    filters.englishPolicies.length > 0 &&
    !filters.englishPolicies.includes(normalizeValue(item.english_requirement_status))
  ) {
    return false;
  }
  if (!skip.has("english_exams") && filters.englishExams.length > 0) {
    const values = englishExamValues(item);
    if (!filters.englishExams.some((value) => values.has(value.toLowerCase()))) {
      return false;
    }
  }
  if (!matchesEnglishScoreFilters(item, filters)) {
    return false;
  }
  if (!matchesNumericMax(item.gre_min_total, filters.greMaxTotal)) {
    return false;
  }
  if (!matchesNumericMax(item.gre_min_verbal, filters.greMaxVerbal)) {
    return false;
  }
  if (!matchesNumericMax(item.gre_min_quantitative, filters.greMaxQuantitative)) {
    return false;
  }
  if (!matchesNumericMax(item.gre_min_writing, filters.greMaxWriting)) {
    return false;
  }
  if (!matchesNumericMin(item.gre_valid_within_years, filters.greValidYearsMin)) {
    return false;
  }
  if (!matchesNumericMax(item.credit_hours, filters.creditHoursMax)) {
    return false;
  }
  if (!matchesNumericMax(item.duration_months, filters.durationMonthsMax)) {
    return false;
  }
  if (!matchesNumericMax(item.gpa_min, filters.gpaMax)) {
    return false;
  }
  if (!matchesNumericMax(item.science_gpa_min, filters.scienceGpaMax)) {
    return false;
  }
  if (!matchesDateOnOrAfter(item.application_open_date, filters.openAfter)) {
    return false;
  }
  if (!matchesDateOnOrBefore(item.application_deadline_date, filters.deadlineBy)) {
    return false;
  }
  if (!matchesDateOnOrAfter(item.interview_start_date, filters.interviewStartAfter)) {
    return false;
  }
  if (!matchesDateOnOrBefore(item.interview_end_date, filters.interviewEndBy)) {
    return false;
  }
  if (!matchesDateOnOrAfter(item.cohort_start_date, filters.cohortStartAfter)) {
    return false;
  }
  if (!matchesDateOnOrAfter(item.accreditation_dlr_date, filters.reviewAfter)) {
    return false;
  }
  if (!matchesDateOnOrAfter(item.accreditation_nrd_date, filters.nextReviewAfter)) {
    return false;
  }
  if (!matchesDateOnOrAfter(item.closure_effective_date, filters.closureAfter)) {
    return false;
  }
  if (!matchesDateOnOrAfter(item.last_verified_at, filters.verifiedAfter)) {
    return false;
  }
  if (!matchesNumericMax(item.shadowing_hours, filters.shadowingHoursMax)) {
    return false;
  }
  if (!matchesNumericMax(item.icu_years_min, filters.icuYearsMax)) {
    return false;
  }
  if (!matchesNumericMax(item.recommendation_count, filters.recommendationCountMax)) {
    return false;
  }
  if (!matchesPrerequisiteColumnFilters(item, filters)) {
    return false;
  }
  if (!skip.has("prerequisite_subjects") && filters.prerequisiteSubjects.length > 0) {
    if (!matchesPrerequisiteSubjectFilters(item, filters)) {
      return false;
    }
  } else if (!skip.has("prerequisite_statuses") && filters.prerequisiteStatuses.length > 0) {
    const values = prerequisiteStatusValues(item);
    if (!filters.prerequisiteStatuses.some((value) => values.has(value.toLowerCase()))) {
      return false;
    }
  }
  if (filters.costMin.trim()) {
    const min = Number.parseInt(filters.costMin, 10);
    if (Number.isFinite(min) && (item.total_cost_usd === null || item.total_cost_usd < min)) {
      return false;
    }
  }
  if (filters.costMax.trim()) {
    const max = Number.parseInt(filters.costMax, 10);
    if (Number.isFinite(max) && (item.total_cost_usd === null || item.total_cost_usd > max)) {
      return false;
    }
  }
  return true;
}

function sortItems(items: ExplorerDatasetItem[], filters: ExplorerFilterState): ExplorerDatasetItem[] {
  const output = [...items];
  if (filters.q.trim()) {
    output.sort((a, b) => {
      const aScore = suggestionScore(a, filters.q) ?? [9, 99, a.school_name.toLowerCase()];
      const bScore = suggestionScore(b, filters.q) ?? [9, 99, b.school_name.toLowerCase()];
      const ranked = compareTuple(aScore, bScore);
      if (ranked !== 0) {
        return ranked;
      }
      return a.school_name.localeCompare(b.school_name);
    });
    return output;
  }
  output.sort((a, b) => {
    return (
      a.school_name.localeCompare(b.school_name) ||
      a.location.localeCompare(b.location) ||
      a.state.localeCompare(b.state)
    );
  });
  return output;
}

function facetLabel(key: string, value: string): string {
  if (key === "gre_requirements") {
    return GRE_LABELS[value] ?? value;
  }
  if (key === "shadowing_requirements" || key === "bls_statuses" || key === "acls_statuses" || key === "pals_statuses" || key === "ccrn_statuses") {
    return REQUIREMENT_LABELS[value] ?? value;
  }
  if (key === "english_waiver_statuses") {
    return WAIVER_LABELS[value] ?? value.replaceAll("_", " ");
  }
  if (key === "accreditation_decisions") {
    return value === "unknown" ? "Unknown" : value;
  }
  if (key === "lifecycles") {
    return LIFECYCLE_LABELS[value] ?? value.replaceAll("_", " ");
  }
  if (key === "rolling_statuses") {
    return ROLLING_LABELS[value] ?? value;
  }
  if (key === "english_policies") {
    return ENGLISH_POLICY_LABELS[value] ?? value;
  }
  if (key === "english_exams") {
    return ENGLISH_EXAM_LABELS[value] ?? value.replaceAll("_", " ");
  }
  if (key === "prerequisite_subjects") {
    return PREREQUISITE_LABELS[value] ?? value.replaceAll("_", " ");
  }
  if (key === "prerequisite_statuses") {
    return PREREQUISITE_STATUS_LABELS[value] ?? value.replaceAll("_", " ");
  }
  return value;
}

function countFacetOptions(items: ExplorerDatasetItem[], facetKey: string): Map<string, number> {
  const counts = new Map<string, number>();
  const add = (value: string) => counts.set(value, (counts.get(value) ?? 0) + 1);

  items.forEach((item) => {
    if (facetKey === "states") {
      add(String(item.state || ""));
      return;
    }
    if (facetKey === "degrees") {
      add(String(item.degree_type || ""));
      return;
    }
    if (facetKey === "gre_requirements") {
      add(normalizeValue(item.gre_requirement_type));
      return;
    }
    if (facetKey === "shadowing_requirements") {
      add(normalizeValue(item.shadowing_status));
      return;
    }
    if (facetKey === "bls_statuses") {
      add(normalizeValue(item.bls_status));
      return;
    }
    if (facetKey === "acls_statuses") {
      add(normalizeValue(item.acls_status));
      return;
    }
    if (facetKey === "pals_statuses") {
      add(normalizeValue(item.pals_status));
      return;
    }
    if (facetKey === "ccrn_statuses") {
      add(normalizeValue(item.ccrn_status));
      return;
    }
    if (facetKey === "english_waiver_statuses") {
      add(waiverStatusValue(item));
      return;
    }
    if (facetKey === "accreditation_decisions") {
      add(normalizeValue(item.accreditation_decision));
      return;
    }
    if (facetKey === "lifecycles") {
      add(String(item.crna_lifecycle_status || ""));
      return;
    }
    if (facetKey === "rolling_statuses") {
      add(normalizeValue(item.rolling_status));
      return;
    }
    if (facetKey === "english_policies") {
      add(normalizeValue(item.english_requirement_status));
      return;
    }
    if (facetKey === "english_exams") {
      englishExamValues(item).forEach(add);
      return;
    }
    if (facetKey === "prerequisite_subjects") {
      prerequisiteValues(item).forEach(add);
      return;
    }
    if (facetKey === "prerequisite_statuses") {
      prerequisiteStatusValues(item).forEach(add);
    }
  });

  return counts;
}

function currentSelected(filters: ExplorerFilterState, facetKey: string): string[] {
  if (facetKey === "states") return filters.states;
  if (facetKey === "degrees") return filters.degrees;
  if (facetKey === "gre_requirements") return filters.greRequirements;
  if (facetKey === "shadowing_requirements") return filters.shadowingRequirements;
  if (facetKey === "bls_statuses") return filters.blsStatuses;
  if (facetKey === "acls_statuses") return filters.aclsStatuses;
  if (facetKey === "pals_statuses") return filters.palsStatuses;
  if (facetKey === "ccrn_statuses") return filters.ccrnStatuses;
  if (facetKey === "english_waiver_statuses") return filters.englishWaiverStatuses;
  if (facetKey === "accreditation_decisions") return filters.accreditationDecisions;
  if (facetKey === "lifecycles") return filters.lifecycles;
  if (facetKey === "rolling_statuses") return filters.rollingStatuses;
  if (facetKey === "english_policies") return filters.englishPolicies;
  if (facetKey === "english_exams") return filters.englishExams;
  if (facetKey === "prerequisite_subjects") return filters.prerequisiteSubjects;
  if (facetKey === "prerequisite_statuses") return filters.prerequisiteStatuses;
  return [];
}

function facetSortKey(facetKey: string, option: { selected: boolean; count: number; label: string }): [number, number, string] {
  if (facetKey === "states" || facetKey === "degrees" || facetKey === "lifecycles") {
    return [option.selected ? 0 : 1, 0, option.label];
  }
  return [option.selected ? 0 : 1, -option.count, option.label];
}

export function deriveExplorerState(allItems: ExplorerDatasetItem[], filters: ExplorerFilterState): {
  items: ExplorerDatasetItem[];
  total: number;
  facets: Record<string, ExplorerFacetGroup>;
} {
  const items = sortItems(allItems.filter((item) => matchesFilters(item, filters)), filters);
  const facets = Object.fromEntries(
    FACET_DEFINITIONS.map((definition) => {
      const selected = new Set(currentSelected(filters, definition.key));
      const baseItems = allItems.filter((item) => matchesFilters(item, filters, new Set([definition.key])));
      const currentCounts = countFacetOptions(baseItems, definition.key);
      const allCounts = countFacetOptions(allItems, definition.key);
      const values = new Set<string>([...allCounts.keys(), ...selected]);
      const options = Array.from(values).map((value) => ({
        value,
        label: facetLabel(definition.key, value),
        count: currentCounts.get(value) ?? 0,
        selected: selected.has(value),
        available: (currentCounts.get(value) ?? 0) > 0,
      }));
      options.sort((a, b) => {
        const aKey = facetSortKey(definition.key, a);
        const bKey = facetSortKey(definition.key, b);
        if (aKey[0] !== bKey[0]) return aKey[0] - bKey[0];
        if (aKey[1] !== bKey[1]) return aKey[1] - bKey[1];
        return aKey[2].localeCompare(bKey[2]);
      });
      return [
        definition.key,
        {
          key: definition.key,
          label: definition.label,
          selection_mode: "or" as const,
          options,
        },
      ];
    }),
  );

  return { items, total: items.length, facets };
}
