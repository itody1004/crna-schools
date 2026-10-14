export type ExplorerFilterState = {
  q: string;
  cityQuery: string;
  states: string[];
  degrees: string[];
  greRequirements: string[];
  shadowingRequirements: string[];
  blsStatuses: string[];
  aclsStatuses: string[];
  palsStatuses: string[];
  ccrnStatuses: string[];
  englishWaiverStatuses: string[];
  accreditationDecisions: string[];
  lifecycles: string[];
  rollingStatuses: string[];
  englishPolicies: string[];
  englishExams: string[];
  greValidYearsMin: string;
  greMaxTotal: string;
  greMaxVerbal: string;
  greMaxQuantitative: string;
  greMaxWriting: string;
  englishMaxOverall: string;
  englishMaxSpeaking: string;
  englishMaxWriting: string;
  englishMaxReading: string;
  englishMaxListening: string;
  gpaMax: string;
  scienceGpaMax: string;
  creditHoursMax: string;
  durationMonthsMax: string;
  startMonthQuery: string;
  openAfter: string;
  deadlineBy: string;
  interviewStartAfter: string;
  interviewEndBy: string;
  cohortStartAfter: string;
  cohortTermQuery: string;
  reviewAfter: string;
  nextReviewAfter: string;
  closureAfter: string;
  verifiedAfter: string;
  prerequisiteSubjects: string[];
  prerequisiteStatuses: string[];
  prerequisiteSubjectFilters: Record<string, string[]>;
  prerequisiteMode: string;
  icuYearsMax: string;
  shadowingHoursMax: string;
  recommendationCountMax: string;
  costMin: string;
  costMax: string;
  sort: string;
};

export type QueryValue = string | string[] | undefined;

export const DEFAULT_EXPLORER_FILTERS: ExplorerFilterState = {
  q: "",
  states: [],
  degrees: [],
  greRequirements: [],
  shadowingRequirements: [],
  blsStatuses: [],
  aclsStatuses: [],
  palsStatuses: [],
  ccrnStatuses: [],
  lifecycles: [],
  rollingStatuses: [],
  englishPolicies: [],
  englishExams: [],
  greMaxTotal: "",
  greMaxVerbal: "",
  greMaxQuantitative: "",
  greMaxWriting: "",
  englishMaxOverall: "",
  englishMaxSpeaking: "",
  englishMaxWriting: "",
  englishMaxReading: "",
  englishMaxListening: "",
  greValidYearsMin: "",
  gpaMax: "",
  scienceGpaMax: "",
  creditHoursMax: "",
  durationMonthsMax: "",
  startMonthQuery: "",
  openAfter: "",
  deadlineBy: "",
  interviewStartAfter: "",
  interviewEndBy: "",
  cohortStartAfter: "",
  cohortTermQuery: "",
  reviewAfter: "",
  nextReviewAfter: "",
  closureAfter: "",
  verifiedAfter: "",
  cityQuery: "",
  englishWaiverStatuses: [],
  accreditationDecisions: [],
  prerequisiteSubjects: [],
  prerequisiteStatuses: [],
  prerequisiteSubjectFilters: {},
  prerequisiteMode: "any",
  icuYearsMax: "",
  shadowingHoursMax: "",
  recommendationCountMax: "",
  costMin: "",
  costMax: "",
  sort: "name",
};

function many(value: QueryValue): string[] {
  if (!value) {
    return [];
  }
  const values = Array.isArray(value) ? value : [value];
  return values.map((item) => item.trim()).filter(Boolean);
}

function first(value: QueryValue): string {
  if (!value) {
    return "";
  }
  if (Array.isArray(value)) {
    return value[0] ?? "";
  }
  return value;
}

function parseSubjectFilters(value: QueryValue): Record<string, string[]> {
  if (!value) {
    return {};
  }
  const values = Array.isArray(value) ? value : [value];
  const output: Record<string, string[]> = {};
  values.forEach((entry) => {
    const [rawSubject, rawStatuses] = entry.split(":");
    const subject = rawSubject?.trim();
    if (!subject) {
      return;
    }
    const statuses = (rawStatuses ?? "")
      .split(",")
      .map((item) => item.trim())
      .filter(Boolean);
    if (statuses.length > 0) {
      output[subject] = Array.from(new Set(statuses));
    }
  });
  return output;
}

function pushMany(params: URLSearchParams, key: string, values: string[]): void {
  for (const value of values) {
    params.append(key, value);
  }
}

export function parseExplorerFilters(searchParams: Record<string, QueryValue>): ExplorerFilterState {
  return {
    q: first(searchParams.q),
    cityQuery: first(searchParams.city),
    states: many(searchParams.state),
    degrees: many(searchParams.degree),
    greRequirements: many(searchParams.gre),
    shadowingRequirements: many(searchParams.shadowing),
    blsStatuses: many(searchParams.bls),
    aclsStatuses: many(searchParams.acls),
    palsStatuses: many(searchParams.pals),
    ccrnStatuses: many(searchParams.ccrn),
    englishWaiverStatuses: many(searchParams.waiver),
    accreditationDecisions: many(searchParams.coa),
    lifecycles: many(searchParams.lifecycle),
    rollingStatuses: many(searchParams.rolling),
    englishPolicies: many(searchParams.english_policy),
    englishExams: many(searchParams.english_exam),
    greValidYearsMin: first(searchParams.gre_valid_years_min),
    greMaxTotal: first(searchParams.gre_total_max),
    greMaxVerbal: first(searchParams.gre_verbal_max),
    greMaxQuantitative: first(searchParams.gre_quant_max),
    greMaxWriting: first(searchParams.gre_writing_max),
    englishMaxOverall: first(searchParams.english_overall_max),
    englishMaxSpeaking: first(searchParams.english_speaking_max),
    englishMaxWriting: first(searchParams.english_writing_max),
    englishMaxReading: first(searchParams.english_reading_max),
    englishMaxListening: first(searchParams.english_listening_max),
    gpaMax: first(searchParams.gpa_max),
    scienceGpaMax: first(searchParams.science_gpa_max),
    creditHoursMax: first(searchParams.credit_hours_max),
    durationMonthsMax: first(searchParams.duration_months_max),
    startMonthQuery: first(searchParams.start_month),
    openAfter: first(searchParams.open_after),
    deadlineBy: first(searchParams.deadline_by),
    interviewStartAfter: first(searchParams.interview_start_after),
    interviewEndBy: first(searchParams.interview_end_by),
    cohortStartAfter: first(searchParams.cohort_start_after),
    cohortTermQuery: first(searchParams.cohort_start_term),
    reviewAfter: first(searchParams.review_after),
    nextReviewAfter: first(searchParams.next_review_after),
    closureAfter: first(searchParams.closure_after),
    verifiedAfter: first(searchParams.verified_after),
    prerequisiteSubjects: many(searchParams.prerequisite),
    prerequisiteStatuses: many(searchParams.prerequisite_status),
    prerequisiteSubjectFilters: parseSubjectFilters(searchParams.prerequisite_subject_filter),
    prerequisiteMode: first(searchParams.prerequisite_mode) || DEFAULT_EXPLORER_FILTERS.prerequisiteMode,
    icuYearsMax: first(searchParams.icu_years_max),
    shadowingHoursMax: first(searchParams.shadowing_hours_max),
    recommendationCountMax: first(searchParams.recommendation_count_max),
    costMin: first(searchParams.cost_min),
    costMax: first(searchParams.cost_max),
    sort: first(searchParams.sort) || DEFAULT_EXPLORER_FILTERS.sort,
  };
}

export function buildExplorerQuery(filters: ExplorerFilterState): URLSearchParams {
  const params = new URLSearchParams();
  if (filters.q.trim()) {
    params.set("q", filters.q.trim());
  }
  if (filters.cityQuery.trim()) {
    params.set("city", filters.cityQuery.trim());
  }
  pushMany(params, "state", filters.states);
  pushMany(params, "degree", filters.degrees);
  pushMany(params, "gre", filters.greRequirements);
  pushMany(params, "shadowing", filters.shadowingRequirements);
  pushMany(params, "bls", filters.blsStatuses);
  pushMany(params, "acls", filters.aclsStatuses);
  pushMany(params, "pals", filters.palsStatuses);
  pushMany(params, "ccrn", filters.ccrnStatuses);
  pushMany(params, "waiver", filters.englishWaiverStatuses);
  pushMany(params, "coa", filters.accreditationDecisions);
  pushMany(params, "lifecycle", filters.lifecycles);
  pushMany(params, "rolling", filters.rollingStatuses);
  pushMany(params, "english_policy", filters.englishPolicies);
  pushMany(params, "english_exam", filters.englishExams);
  if (filters.greValidYearsMin.trim()) {
    params.set("gre_valid_years_min", filters.greValidYearsMin.trim());
  }
  if (filters.greMaxTotal.trim()) {
    params.set("gre_total_max", filters.greMaxTotal.trim());
  }
  if (filters.greMaxVerbal.trim()) {
    params.set("gre_verbal_max", filters.greMaxVerbal.trim());
  }
  if (filters.greMaxQuantitative.trim()) {
    params.set("gre_quant_max", filters.greMaxQuantitative.trim());
  }
  if (filters.greMaxWriting.trim()) {
    params.set("gre_writing_max", filters.greMaxWriting.trim());
  }
  if (filters.englishMaxOverall.trim()) {
    params.set("english_overall_max", filters.englishMaxOverall.trim());
  }
  if (filters.englishMaxSpeaking.trim()) {
    params.set("english_speaking_max", filters.englishMaxSpeaking.trim());
  }
  if (filters.englishMaxWriting.trim()) {
    params.set("english_writing_max", filters.englishMaxWriting.trim());
  }
  if (filters.englishMaxReading.trim()) {
    params.set("english_reading_max", filters.englishMaxReading.trim());
  }
  if (filters.englishMaxListening.trim()) {
    params.set("english_listening_max", filters.englishMaxListening.trim());
  }
  if (filters.gpaMax.trim()) {
    params.set("gpa_max", filters.gpaMax.trim());
  }
  if (filters.scienceGpaMax.trim()) {
    params.set("science_gpa_max", filters.scienceGpaMax.trim());
  }
  if (filters.creditHoursMax.trim()) {
    params.set("credit_hours_max", filters.creditHoursMax.trim());
  }
  if (filters.durationMonthsMax.trim()) {
    params.set("duration_months_max", filters.durationMonthsMax.trim());
  }
  if (filters.startMonthQuery.trim()) {
    params.set("start_month", filters.startMonthQuery.trim());
  }
  if (filters.openAfter.trim()) {
    params.set("open_after", filters.openAfter.trim());
  }
  if (filters.deadlineBy.trim()) {
    params.set("deadline_by", filters.deadlineBy.trim());
  }
  if (filters.interviewStartAfter.trim()) {
    params.set("interview_start_after", filters.interviewStartAfter.trim());
  }
  if (filters.interviewEndBy.trim()) {
    params.set("interview_end_by", filters.interviewEndBy.trim());
  }
  if (filters.cohortStartAfter.trim()) {
    params.set("cohort_start_after", filters.cohortStartAfter.trim());
  }
  if (filters.cohortTermQuery.trim()) {
    params.set("cohort_start_term", filters.cohortTermQuery.trim());
  }
  if (filters.reviewAfter.trim()) {
    params.set("review_after", filters.reviewAfter.trim());
  }
  if (filters.nextReviewAfter.trim()) {
    params.set("next_review_after", filters.nextReviewAfter.trim());
  }
  if (filters.closureAfter.trim()) {
    params.set("closure_after", filters.closureAfter.trim());
  }
  if (filters.verifiedAfter.trim()) {
    params.set("verified_after", filters.verifiedAfter.trim());
  }
  pushMany(params, "prerequisite", filters.prerequisiteSubjects);
  pushMany(params, "prerequisite_status", filters.prerequisiteStatuses);
  Object.entries(filters.prerequisiteSubjectFilters)
    .sort(([left], [right]) => left.localeCompare(right))
    .forEach(([subject, statuses]) => {
      if (statuses.length > 0) {
        params.append("prerequisite_subject_filter", `${subject}:${statuses.join(",")}`);
      }
    });
  if (filters.prerequisiteMode !== DEFAULT_EXPLORER_FILTERS.prerequisiteMode) {
    params.set("prerequisite_mode", filters.prerequisiteMode);
  }
  if (filters.icuYearsMax.trim()) {
    params.set("icu_years_max", filters.icuYearsMax.trim());
  }
  if (filters.shadowingHoursMax.trim()) {
    params.set("shadowing_hours_max", filters.shadowingHoursMax.trim());
  }
  if (filters.recommendationCountMax.trim()) {
    params.set("recommendation_count_max", filters.recommendationCountMax.trim());
  }
  if (filters.costMin.trim()) {
    params.set("cost_min", filters.costMin.trim());
  }
  if (filters.costMax.trim()) {
    params.set("cost_max", filters.costMax.trim());
  }
  if (filters.sort !== DEFAULT_EXPLORER_FILTERS.sort) {
    params.set("sort", filters.sort);
  }
  return params;
}
