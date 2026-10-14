import type { ExplorerDatasetItem } from "@/shared/api";

const PREREQUISITE_STATUS_LABELS: Record<string, string> = {
  required: "Required",
  recommended: "Recommended",
  optional: "Optional",
  not_required: "Not required",
  no_coursework: "No prerequisite coursework",
  not_listed: "Not listed",
};

export function formatCost(value: number | null): string {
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

export function formatGre(value: ExplorerDatasetItem["gre_requirement_type"]): string {
  if (!value) {
    return "unknown";
  }
  return value.replaceAll("_", " ");
}

export function formatRequirement(value: string | null): string {
  if (!value) {
    return "unknown";
  }
  return value.replaceAll("_", " ");
}

export function formatNumberValue(value: number | null): string {
  return value == null ? "n/a" : `${value}`;
}

export function formatRolling(value: ExplorerDatasetItem["rolling_status"]): string {
  if (!value) {
    return "unknown";
  }
  if (value === "dated") {
    return "fixed deadline";
  }
  return value.replaceAll("_", " ");
}

export function formatLifecycle(value: ExplorerDatasetItem["crna_lifecycle_status"]): string {
  return value === "closing_announced" ? "closing" : value;
}

export function formatDate(value: string | null): string {
  return value ?? "n/a";
}

export function formatExamList(value: string[]): string {
  if (value.length === 0) {
    return "n/a";
  }
  return value.map((item) => item.replaceAll("_", " ")).join(", ");
}

export function formatPrerequisiteStatus(value: string): string {
  return PREREQUISITE_STATUS_LABELS[value] ?? value.replaceAll("_", " ");
}

export function detailBadges(item: ExplorerDatasetItem): string[] {
  const badges: string[] = [];
  if (item.gre_requirement_type) {
    badges.push(`GRE ${formatGre(item.gre_requirement_type)}`);
  }
  if (item.rolling_status) {
    badges.push(formatRolling(item.rolling_status));
  }
  if (item.english_requirement_status) {
    badges.push(`English ${item.english_requirement_status}`);
  }
  if (item.prerequisite_count > 0) {
    badges.push(`Prereqs ${item.prerequisite_count}`);
  } else if (item.has_prerequisite_coursework === false) {
    badges.push("No prerequisite coursework");
  }
  return badges;
}
