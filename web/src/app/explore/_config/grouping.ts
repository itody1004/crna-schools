import type { ColumnGroupMeta } from "./columns/types";

export const GROUP_LAYOUT: Array<{ section: string; subgroups: string[] }> = [
  { section: "Basics", subgroups: ["Program"] },
  { section: "Application", subgroups: ["Timeline", "Cost"] },
  {
    section: "Eligibility",
    subgroups: [
      "Academic",
      "GRE",
      "English",
      "Requirements",
      "Foundational sciences",
      "Clinical sciences",
      "Supporting coursework",
    ],
  },
  { section: "Matriculation", subgroups: ["Start"] },
  { section: "Status", subgroups: ["Accreditation", "Tracking"] },
];

const FOUNDATIONAL_PREREQUISITES = new Set([
  "statistics",
  "chemistry_general",
  "chemistry_organic",
  "chemistry_flexible",
  "chemistry_physics",
  "chemistry_organic_or_biochemistry",
  "biochemistry",
  "biology",
  "anatomy",
  "physiology",
  "anatomy_physiology",
  "microbiology",
  "physics",
]);

const CLINICAL_PREREQUISITES = new Set(["pathophysiology", "pharmacology", "health_assessment"]);

function prerequisiteSubgroup(subjectKey: string): string {
  if (FOUNDATIONAL_PREREQUISITES.has(subjectKey)) {
    return "Foundational sciences";
  }
  if (CLINICAL_PREREQUISITES.has(subjectKey)) {
    return "Clinical sciences";
  }
  return "Supporting coursework";
}

export function groupMetaForColumnKey(key: string): ColumnGroupMeta {
  if (key.startsWith("prerequisite__")) {
    const subjectKey = key.replace("prerequisite__", "");
    return {
      section: "Eligibility",
      subgroup: prerequisiteSubgroup(subjectKey),
    };
  }

  if (["school_name", "state", "location", "degree_type", "credit_hours", "duration_months", "starting_month"].includes(key)) {
    return { section: "Basics", subgroup: "Program" };
  }

  if (["rolling_status", "application_open_raw", "application_deadline_raw", "interview_start_date", "interview_end_date"].includes(key)) {
    return { section: "Application", subgroup: "Timeline" };
  }

  if (["total_cost_usd"].includes(key)) {
    return { section: "Application", subgroup: "Cost" };
  }

  if (["gpa_min", "science_gpa_min", "icu_years_min"].includes(key)) {
    return { section: "Eligibility", subgroup: "Academic" };
  }

  if (["gre_requirement_type", "gre_min_total", "gre_min_verbal", "gre_min_quantitative", "gre_min_writing", "gre_valid_within_years"].includes(key)) {
    return { section: "Eligibility", subgroup: "GRE" };
  }

  if (["english_requirement_status", "english_exam_keys", "english_has_waiver"].includes(key)) {
    return { section: "Eligibility", subgroup: "English" };
  }

  if (["shadowing_status", "shadowing_hours", "recommendation_count", "bls_status", "acls_status", "pals_status", "ccrn_status"].includes(key)) {
    return { section: "Eligibility", subgroup: "Requirements" };
  }

  if (["cohort_start_date", "cohort_start_term"].includes(key)) {
    return { section: "Matriculation", subgroup: "Start" };
  }

  if (["accreditation_decision", "accreditation_dlr_date", "accreditation_nrd_date", "closure_effective_date"].includes(key)) {
    return { section: "Status", subgroup: "Accreditation" };
  }

  if (["crna_lifecycle_status", "last_verified_at"].includes(key)) {
    return { section: "Status", subgroup: "Tracking" };
  }

  return { section: "Basics", subgroup: "Program" };
}
