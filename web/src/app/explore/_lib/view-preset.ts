import { DEFAULT_EXPLORER_FILTERS, type ExplorerFilterState } from "./search-state";
import type { ColumnDescriptor, ColumnPreference } from "../_config/table-columns";

export const EXPLORE_PERSONAL_PRESET_KEY = "crna.explore.myPreset";

const ARRAY_FILTER_KEYS = [
  "states",
  "degrees",
  "greRequirements",
  "shadowingRequirements",
  "blsStatuses",
  "aclsStatuses",
  "palsStatuses",
  "ccrnStatuses",
  "englishWaiverStatuses",
  "accreditationDecisions",
  "lifecycles",
  "rollingStatuses",
  "englishPolicies",
  "englishExams",
  "prerequisiteSubjects",
  "prerequisiteStatuses",
] as const satisfies ReadonlyArray<keyof ExplorerFilterState>;

const STRING_FILTER_KEYS = [
  "q",
  "cityQuery",
  "greValidYearsMin",
  "greMaxTotal",
  "greMaxVerbal",
  "greMaxQuantitative",
  "greMaxWriting",
  "englishMaxOverall",
  "englishMaxSpeaking",
  "englishMaxWriting",
  "englishMaxReading",
  "englishMaxListening",
  "gpaMax",
  "scienceGpaMax",
  "creditHoursMax",
  "durationMonthsMax",
  "startMonthQuery",
  "openAfter",
  "deadlineBy",
  "interviewStartAfter",
  "interviewEndBy",
  "cohortStartAfter",
  "cohortTermQuery",
  "reviewAfter",
  "nextReviewAfter",
  "closureAfter",
  "verifiedAfter",
  "prerequisiteMode",
  "icuYearsMax",
  "shadowingHoursMax",
  "recommendationCountMax",
  "costMin",
  "costMax",
  "sort",
] as const satisfies ReadonlyArray<keyof ExplorerFilterState>;

type ExplorePersonalPresetPayload = {
  version: 1;
  savedAt: string;
  filters: ExplorerFilterState;
  columns: Record<string, ColumnPreference>;
};

export function hasExplorePersonalPreset(): boolean {
  if (typeof window === "undefined") {
    return false;
  }
  return Boolean(window.localStorage.getItem(EXPLORE_PERSONAL_PRESET_KEY));
}

export function saveExplorePersonalPreset(payload: {
  filters: ExplorerFilterState;
  columns: Record<string, ColumnPreference>;
}): void {
  if (typeof window === "undefined") {
    return;
  }
  const nextPayload: ExplorePersonalPresetPayload = {
    version: 1,
    savedAt: new Date().toISOString(),
    filters: payload.filters,
    columns: payload.columns,
  };
  window.localStorage.setItem(EXPLORE_PERSONAL_PRESET_KEY, JSON.stringify(nextPayload));
}

export function deleteExplorePersonalPreset(): void {
  if (typeof window === "undefined") {
    return;
  }
  window.localStorage.removeItem(EXPLORE_PERSONAL_PRESET_KEY);
}

export function loadExplorePersonalPreset(
  descriptors: ColumnDescriptor[],
): {
  filters: ExplorerFilterState;
  columns: Record<string, ColumnPreference>;
} | null {
  if (typeof window === "undefined") {
    return null;
  }

  const raw = window.localStorage.getItem(EXPLORE_PERSONAL_PRESET_KEY);
  if (!raw) {
    return null;
  }

  try {
    const parsed = JSON.parse(raw) as Partial<ExplorePersonalPresetPayload> | null;
    return {
      filters: normalizeFilters(parsed?.filters),
      columns: normalizeColumns(parsed?.columns, descriptors),
    };
  } catch {
    return null;
  }
}

function normalizeFilters(raw: unknown): ExplorerFilterState {
  const candidate = raw && typeof raw === "object" ? (raw as Partial<ExplorerFilterState>) : {};
  const next: ExplorerFilterState = {
    ...DEFAULT_EXPLORER_FILTERS,
    prerequisiteSubjectFilters: {},
  };

  for (const key of STRING_FILTER_KEYS) {
    const value = candidate[key];
    next[key] = typeof value === "string" ? value : DEFAULT_EXPLORER_FILTERS[key];
  }

  for (const key of ARRAY_FILTER_KEYS) {
    const value = candidate[key];
    next[key] = Array.isArray(value)
      ? value.filter((item): item is string => typeof item === "string")
      : DEFAULT_EXPLORER_FILTERS[key];
  }

  next.prerequisiteSubjectFilters = normalizeSubjectFilters(candidate.prerequisiteSubjectFilters);
  return next;
}

function normalizeSubjectFilters(raw: unknown): Record<string, string[]> {
  if (!raw || typeof raw !== "object") {
    return {};
  }

  const output: Record<string, string[]> = {};
  for (const [key, value] of Object.entries(raw as Record<string, unknown>)) {
    if (!Array.isArray(value)) {
      continue;
    }
    const statuses = value.filter((item): item is string => typeof item === "string");
    if (statuses.length > 0) {
      output[key] = statuses;
    }
  }
  return output;
}

function normalizeColumns(
  raw: unknown,
  descriptors: ColumnDescriptor[],
): Record<string, ColumnPreference> {
  const defaults = Object.fromEntries(
    descriptors.map((descriptor) => [
      descriptor.key,
      {
        hidden: false,
        pinned: descriptor.defaultPinned ?? null,
      },
    ]),
  ) as Record<string, ColumnPreference>;

  if (!raw || typeof raw !== "object") {
    return defaults;
  }

  for (const descriptor of descriptors) {
    const value = (raw as Record<string, unknown>)[descriptor.key];
    if (!value || typeof value !== "object") {
      continue;
    }
    const hidden = typeof (value as { hidden?: unknown }).hidden === "boolean"
      ? (value as { hidden: boolean }).hidden
      : defaults[descriptor.key].hidden;
    const pinnedValue = (value as { pinned?: unknown }).pinned;
    const pinned = pinnedValue === "left" || pinnedValue === "right" ? pinnedValue : null;
    defaults[descriptor.key] = { hidden, pinned };
  }

  return defaults;
}
