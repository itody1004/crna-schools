const SERVER_API_BASE =
  process.env.INTERNAL_API_BASE_URL ||
  "http://127.0.0.1:8000";
const BROWSER_API_BASE = "/api/backend";

function buildApiUrl(path: string): string {
  if (typeof window !== "undefined") {
    return `${BROWSER_API_BASE}${path}`;
  }
  return `${SERVER_API_BASE}${path}`;
}

export type LifecycleStatus = "active" | "closing_announced" | "inactive";
export type RollingStatus = "rolling" | "dated" | "unknown" | null;
export type GreRequirementType = "required" | "not_required" | "conditional" | "preferred" | "unknown" | null;
export type RequirementStatus = "required" | "conditional" | "preferred" | "unknown" | null;

export type PrerequisiteRequirementLevel =
  | "required"
  | "recommended"
  | "preferred"
  | "optional"
  | "conditional"
  | "not_required"
  | "no_coursework"
  | "unknown"
  | null;

export type PrerequisiteSubjectForm =
  | "atomic_course"
  | "combined_course"
  | "combined_sequence"
  | "broad_requirement"
  | null;

export type PrerequisiteRow = {
  page_current_id: string | null;
  rule_no: number;
  branch_no: number;
  row_no: number;
  subject_key: string | null;
  subject_form: PrerequisiteSubjectForm;
  display_label: string;
  tooltip_note: string | null;
  requirement_level: PrerequisiteRequirementLevel;
  requirement_label: string | null;
  min_credits: number | null;
  min_grade: string | null;
  lab_required: boolean | null;
  recency_note: string | null;
  equivalency_note: string | null;
  note: string | null;
  evidence_snippet: string | null;
  source_url: string | null;
};

export type PrerequisiteRuleGroup = {
  rule_no: number;
  summary: string;
  branches: Array<{
    branch_no: number;
    summary: string;
    rows: PrerequisiteRow[];
  }>;
};

export type SchoolListItem = {
  id: string;
  state: string;
  location: string;
  school_name: string;
  program_name: string | null;
  latitude: number | null;
  longitude: number | null;
  geo_confidence: string | null;
  degree_type: string;
  total_cost_usd: number | null;
  credit_hours: number | null;
  duration_months: number | null;
  starting_month: string | null;
  web_url: string | null;
  last_verified_at: string | null;
  crna_lifecycle_status: LifecycleStatus;
  gre_requirement_type: GreRequirementType;
  gre_min_total: number | null;
  gre_min_verbal: number | null;
  gre_min_quantitative: number | null;
  gre_min_writing: number | null;
  gre_valid_within_years: number | null;
  english_requirement_status: string | null;
  english_exam_keys: string[];
  english_has_waiver: boolean;
  english_score_summary: string[];
  gpa_min: number | null;
  science_gpa_min: number | null;
  icu_years_min: number | null;
  shadowing_status: RequirementStatus;
  shadowing_hours: number | null;
  recommendation_count: number | null;
  bls_status: RequirementStatus;
  acls_status: RequirementStatus;
  pals_status: RequirementStatus;
  ccrn_status: RequirementStatus;
  prerequisite_count: number;
  prerequisite_summary: string[];
  prerequisite_overview: string | null;
  has_prerequisite_coursework: boolean | null;
  prerequisite_policy_note: string | null;
  accreditation_nrd_date: string | null;
  accreditation_dlr_date: string | null;
  accreditation_decision: string | null;
  closure_effective_raw: string | null;
  closure_effective_date: string | null;
  application_open_raw: string | null;
  application_open_date: string | null;
  application_deadline_raw: string | null;
  application_deadline_date: string | null;
  interview_start_date: string | null;
  interview_end_date: string | null;
  cohort_start_date: string | null;
  cohort_start_term: string | null;
  rolling_status: RollingStatus;
};

export type SchoolListResponse = {
  items: SchoolListItem[];
  pagination: {
    page: number;
    page_size: number;
    total: number;
    total_pages: number;
  };
};

export type ExplorerDatasetItem = SchoolListItem & {
  aliases: string[];
  search_text: string;
  english_overall_scores: Record<string, number>;
  english_section_scores: Record<string, Record<string, number>>;
  prerequisite_subject_keys: string[];
  prerequisite_alternative_subject_keys: string[];
  prerequisite_subject_cell_meta: Record<
    string,
    {
      display_min_grade: string | null;
      has_mixed_min_grade: boolean;
      is_alternative: boolean;
      tooltip: string | null;
      statuses: string[];
    }
  >;
  prerequisite_subject_tooltips: Record<string, string>;
  prerequisite_status_by_subject: Record<string, string[]>;
  prerequisite_status_values: string[];
};

export type ExplorerDatasetResponse = {
  items: ExplorerDatasetItem[];
  total: number;
};

export type ExplorerFacetOption = {
  value: string;
  label: string;
  count: number;
  selected: boolean;
  available: boolean;
};

export type ExplorerFacetGroup = {
  key: string;
  label: string;
  selection_mode: "or";
  options: ExplorerFacetOption[];
};

export type SchoolMapResponse = {
  points: Array<{
    id: string;
    name: string;
    city: string;
    state: string;
    lat: number;
    lng: number;
    status: LifecycleStatus;
  }>;
  summary: {
    total_filtered: number;
    coordinates_ready: number;
    active_count: number;
    closing_count: number;
    inactive_count: number;
  };
};

export type SchoolDetailResponse = {
  school: {
    id: string;
    state: string;
    location: string;
    name: string;
    slug: string;
    latitude: number | null;
    longitude: number | null;
    geo_confidence: string | null;
  };
  programs: Array<{
    id: string;
    degree_type: string;
    total_cost_usd: number | null;
    credit_hours: number | null;
    starting_month: string | null;
    web_url: string | null;
    last_verified_at: string | null;
    school_search_id: string | null;
    crna_lifecycle_status: LifecycleStatus;
    status_reason: string | null;
    gre_requirement_type: GreRequirementType;
    gpa_min: number | null;
    science_gpa_min: number | null;
    icu_years_min: number | null;
    gre_min_total: number | null;
    gre_min_verbal: number | null;
    gre_min_quantitative: number | null;
    gre_min_writing: number | null;
    gre_valid_within_years: number | null;
    shadowing_status: RequirementStatus;
    shadowing_hours: number | null;
    recommendation_count: number | null;
    has_prerequisite_coursework: boolean | null;
    prerequisite_policy_note: string | null;
    prerequisite_overview: string | null;
    bls_status: RequirementStatus;
    acls_status: RequirementStatus;
    pals_status: RequirementStatus;
    ccrn_status: RequirementStatus;
    detail_program_name: string | null;
    detail_address_raw: string | null;
    detail_phone_raw: string | null;
    detail_website_url: string | null;
    detail_email: string | null;
    profile_accreditation_status: string | null;
    profile_dlr_raw: string | null;
    profile_dlr_date: string | null;
    profile_nrd_raw: string | null;
    profile_nrd_date: string | null;
    program_administrator_raw: string | null;
    program_highlights_raw: string | null;
    contacts_raw: Record<string, string> | null;
    coa_program_name: string | null;
    nrd_raw: string | null;
    dlr_raw: string | null;
    decision: string | null;
    dlr_date: string | null;
    nrd_date: string | null;
    decision_pdf_url: string | null;
    closure_effective_raw: string | null;
    closure_effective_date: string | null;
    source_table_url: string | null;
    application_open_raw: string | null;
    application_open_date: string | null;
    application_deadline_raw: string | null;
    application_deadline_date: string | null;
    interview_start_date: string | null;
    interview_end_date: string | null;
    cohort_start_date: string | null;
    cohort_start_term: string | null;
    rolling_status: RollingStatus;
    prerequisite_summary: string[];
    prerequisites: PrerequisiteRow[];
    prerequisite_rule_groups: PrerequisiteRuleGroup[];
    degree_options: Array<{
      degree_option_key: string;
      degree_option_title: string;
      full_time_part_time: string | null;
      degree_awarded: string | null;
      degree_type_raw: string | null;
      degree_structure: string | null;
      program_design: string | null;
      program_design_other: string | null;
      academic_unit: string | null;
      academic_unit_other: string | null;
      duration_months: number | null;
      start_month: string | null;
      end_month: string | null;
      credit_hours: number | null;
      distance_education_status: string | null;
      didactic_methods_raw: string | null;
      comments_raw: string | null;
      degree_required_for_admission_raw: string | null;
      suggested_gre_raw: string | null;
      prerequisite_courses_required_raw: string | null;
      other_admission_requirements_raw: string | null;
      application_deadline_month: string | null;
      avg_qualified_applicants: number | null;
      avg_class_size: number | null;
      tuition_in_state_usd: number | null;
      tuition_out_state_usd: number | null;
      other_fees_usd: number | null;
      other_fees_description_raw: string | null;
      attrition_rate_pct: number | null;
      cert_pass_rate_pct: number | null;
      employment_rate_pct: number | null;
      total_clinical_sites: number | null;
      clinical_sites_summary_raw: string | null;
      avg_cases: number | null;
      avg_anesthesia_hours: number | null;
      certifications_required_raw: string | null;
      critical_care_years_required: number | null;
      suggested_gpa: number | null;
      suggested_science_gpa: number | null;
    }>;
  }>;
};

export type CompareResponse = {
  columns: string[];
  rows: Array<Record<string, string | number | null>>;
};

export type OpsSummaryResponse = {
  lifecycle_counts: Record<string, number>;
  geo: {
    total_schools: number;
    geocoded_schools: number;
    missing_geocode_schools: number;
  };
  profiles: {
    profiled_programs: number;
    programs_missing_detail_address: number;
  };
  storage: {
    school_programs: number;
    school_search_current: number;
    school_search_snapshots: number;
    coa_current: number;
    coa_snapshots: number;
    program_aliases: number;
    site_data_programs: number;
    site_data_pages_current: number;
    site_data_page_snapshots: number;
    site_detail_certifications: number;
    site_detail_english_scores: number;
    site_detail_prerequisites: number;
    site_detail_prerequisites_v2: number;
    site_detail_cost_items: number;
    match_review_queue: number;
  };
  prerequisite_v2: {
    programs: number;
    policy_false_programs: number;
    legacy_only_programs: number;
    dangling_ref_rows: number;
    invalid_combined_subject_rows: number;
  };
  sources: {
    school_search_latest_fetched_at: string | null;
    coa_latest_fetched_at: string | null;
    site_data_latest_fetched_at: string | null;
    school_search_rows: number;
    coa_rows: number;
    site_data_page_rows: number;
    site_data_verified_rows: number;
    site_data_needs_browser_profiles: number;
  };
  reviews: {
    open_total: number;
    resolved_total: number;
    recent: Array<{
      coa_program_name: string;
      state_code: string;
      note: string | null;
      updated_at: string;
    }>;
  };
};

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const headers = new Headers(init?.headers ?? undefined);
  const hasBody = init?.body !== undefined && init.body !== null;
  if (hasBody && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  const res = await fetch(buildApiUrl(path), {
    ...init,
    cache: "no-store",
    headers,
  });
  if (!res.ok) {
    let detail = `${res.status} ${res.statusText}`;
    try {
      const body = await res.json();
      if (typeof body?.detail === "string" && body.detail.trim()) {
        detail = body.detail;
      } else if (typeof body?.message === "string" && body.message.trim()) {
        detail = body.message;
      } else if (typeof body?.error === "string" && body.error.trim()) {
        detail = body.error;
      }
    } catch {
      // keep default detail
    }
    throw new Error(detail);
  }
  return (await res.json()) as T;
}

export async function fetchSchools(query: URLSearchParams): Promise<SchoolListResponse> {
  return request<SchoolListResponse>(`/schools?${query.toString()}`);
}

export async function fetchSchoolMap(query: URLSearchParams): Promise<SchoolMapResponse> {
  return request<SchoolMapResponse>(`/schools/map?${query.toString()}`);
}

export async function fetchExplorerDataset(): Promise<ExplorerDatasetResponse> {
  return request<ExplorerDatasetResponse>("/schools/explorer/dataset");
}

export async function fetchSchoolDetail(schoolId: string): Promise<SchoolDetailResponse> {
  return request<SchoolDetailResponse>(`/schools/${schoolId}`);
}

export async function fetchCompare(ids: string[]): Promise<CompareResponse> {
  return request<CompareResponse>("/schools/compare", {
    method: "POST",
    body: JSON.stringify({ ids }),
  });
}

export async function fetchOpsSummary(): Promise<OpsSummaryResponse> {
  return request<OpsSummaryResponse>("/internal/ops/summary");
}
