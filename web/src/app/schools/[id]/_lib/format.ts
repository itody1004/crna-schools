import type { SchoolDetailResponse } from "@/shared/api";

export type Metric = {
  label: string;
  value: string;
};

export type SchoolProgram = SchoolDetailResponse["programs"][number];

export function formatDate(value: string | null): string {
  if (!value) {
    return "n/a";
  }
  const parsed = new Date(value);
  if (Number.isNaN(parsed.getTime())) {
    return value;
  }
  return parsed.toLocaleDateString("en-US", { dateStyle: "medium" });
}

export function formatNumber(value: number | null): string {
  if (value == null) {
    return "n/a";
  }
  return new Intl.NumberFormat("en-US", { maximumFractionDigits: 2 }).format(value);
}

export function formatMoney(value: number | null): string {
  if (value == null) {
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

export function formatPercent(value: number | null): string {
  return value == null ? "n/a" : `${formatNumber(value)}%`;
}

export function formatText(value: string | null | undefined): string {
  if (!value) {
    return "n/a";
  }
  const trimmed = value.replace(/[\u200b\u200f\ufeff]/g, " ").trim();
  if (!trimmed) {
    return "n/a";
  }
  return trimmed === "unknown" ? "unknown" : trimmed;
}

export function formatChoice(primary: string | null | undefined, other: string | null | undefined): string {
  const primaryText = formatText(primary);
  if (primaryText === "Other") {
    return formatText(other);
  }
  return primaryText !== "n/a" ? primaryText : formatText(other);
}

export function formatYears(value: number | null): string {
  if (value == null) {
    return "n/a";
  }
  return `${formatNumber(value)} ${Math.abs(value - 1) < 0.000001 ? "year" : "years"}`;
}

export function formatReviewDate(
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

export function formatRequirementLevel(value: string | null | undefined): string {
  const text = formatText(value);
  return text === "n/a" ? text : text.replaceAll("_", " ");
}

export function formatUrlLabel(value: string | null): string {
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

export function splitIntoParagraphs(value: string | null | undefined): string[] {
  const text = formatText(value);
  if (text === "n/a") {
    return [];
  }
  const sentences = text.split(/(?<=[.!?])\s+(?=[A-Z])/).filter(Boolean);
  if (sentences.length <= 2) {
    return [text];
  }
  const paragraphs: string[] = [];
  for (let index = 0; index < sentences.length; index += 2) {
    paragraphs.push(sentences.slice(index, index + 2).join(" "));
  }
  return paragraphs;
}
