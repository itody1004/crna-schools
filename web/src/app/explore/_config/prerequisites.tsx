import { useEffect, useId, useRef, useState } from "react";
import type { ICellRendererParams } from "ag-grid-community";
import { createPortal } from "react-dom";

import type { ExplorerDatasetItem } from "@/shared/api";

import { formatPrerequisiteStatus } from "../_lib/display";
import type { ColumnDescriptor, ColumnPreference } from "./columns/types";
import styles from "../page.module.css";

const PREREQUISITE_SUBJECT_LABELS: Record<string, string> = {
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
};

const PREREQUISITE_SUBJECT_ORDER = [
  "statistics",
  "general_chemistry",
  "inorganic_chemistry",
  "organic_chemistry",
  "biochemistry",
  "biology",
  "anatomy",
  "physiology",
  "microbiology",
  "pathophysiology",
  "pharmacology",
  "physics",
  "health_assessment",
  "research",
  "writing",
  "social_science",
  "upper_level_science_math",
  "other",
] as const;

export function prerequisiteSubjectLabel(subjectKey: string): string {
  return PREREQUISITE_SUBJECT_LABELS[subjectKey] ?? subjectKey.replaceAll("_", " ");
}

export function subjectColumnKey(subjectKey: string): string {
  return `prerequisite__${subjectKey}`;
}

function prerequisiteStatusesForSubject(item: ExplorerDatasetItem, subjectKey: string): string[] {
  return (item.prerequisite_status_by_subject[subjectKey] ?? [])
    .map((value) => value.toLowerCase())
    .filter(Boolean);
}

function AlternativeRequirementTrigger({
  description,
}: {
  description: string;
}) {
  const triggerRef = useRef<HTMLButtonElement | null>(null);
  const popoverRef = useRef<HTMLDivElement | null>(null);
  const popoverId = useId();
  const [open, setOpen] = useState(false);
  const [position, setPosition] = useState<{ top: number; left: number } | null>(null);

  const openPopover = () => {
    const rect = triggerRef.current?.getBoundingClientRect();
    if (rect) {
      const width = Math.min(320, window.innerWidth - 24);
      const left = Math.max(12, Math.min(rect.left, window.innerWidth - width - 12));
      const top = rect.bottom + 10;
      setPosition({ top, left });
    }
    setOpen(true);
  };

  useEffect(() => {
    if (!open) {
      return;
    }
    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        setOpen(false);
      }
    };
    const handlePointerDown = (event: MouseEvent) => {
      const target = event.target as Node | null;
      if (
        triggerRef.current?.contains(target ?? null) ||
        popoverRef.current?.contains(target ?? null)
      ) {
        return;
      }
      setOpen(false);
    };
    window.addEventListener("keydown", handleKeyDown);
    window.addEventListener("mousedown", handlePointerDown);
    return () => {
      window.removeEventListener("keydown", handleKeyDown);
      window.removeEventListener("mousedown", handlePointerDown);
    };
  }, [open]);

  return (
    <>
      <button
        aria-controls={open ? popoverId : undefined}
        aria-expanded={open}
        aria-haspopup="dialog"
        className={styles.prerequisiteAltTrigger}
        onClick={(event) => {
          event.preventDefault();
          event.stopPropagation();
          if (open) {
            setOpen(false);
            return;
          }
          openPopover();
        }}
        onMouseDown={(event) => {
          event.stopPropagation();
        }}
        ref={triggerRef}
        title="Show alternative prerequisite options"
        type="button"
      >
        (OR)
      </button>
      {open && position && typeof document !== "undefined"
        ? createPortal(
            <div
              aria-modal="false"
              className={styles.prerequisiteAltPopover}
              id={popoverId}
              onClick={(event) => event.stopPropagation()}
              ref={popoverRef}
              role="dialog"
              style={{ top: `${position.top}px`, left: `${position.left}px` }}
            >
              <div className={styles.prerequisiteAltPopoverHeader}>
                <strong>Alternative prerequisite</strong>
                <button
                  aria-label="Close alternative prerequisite popover"
                  className={styles.prerequisiteAltPopoverClose}
                  onClick={() => setOpen(false)}
                  type="button"
                >
                  ×
                </button>
              </div>
              <p>{description}</p>
            </div>,
            document.body,
          )
        : null}
    </>
  );
}

function prerequisiteSubjectTooltip(item: ExplorerDatasetItem | undefined, subjectKey: string): string | undefined {
  if (!item) {
    return undefined;
  }
  return item.prerequisite_subject_tooltips[subjectKey];
}

function prerequisiteSubjectCellMeta(item: ExplorerDatasetItem | undefined, subjectKey: string) {
  if (!item) {
    return undefined;
  }
  return item.prerequisite_subject_cell_meta[subjectKey];
}

function isAlternativePrerequisite(item: ExplorerDatasetItem | undefined, subjectKey: string): boolean {
  if (!item) {
    return false;
  }
  return item.prerequisite_alternative_subject_keys.includes(subjectKey);
}

function formatPrerequisiteCell(item: ExplorerDatasetItem | undefined, subjectKey: string): string {
  if (!item) {
    return "Not listed";
  }
  const statuses = prerequisiteStatusesForSubject(item, subjectKey);
  if (statuses.length === 0) {
    return "Not listed";
  }
  const meta = prerequisiteSubjectCellMeta(item, subjectKey);
  const statusText = statuses.map(formatPrerequisiteStatus).join(" / ");
  if (!meta) {
    return statusText;
  }
  if (meta.display_min_grade) {
    return `${statusText} · ${meta.display_min_grade}`;
  }
  return statusText;
}

function renderPrerequisiteCell(item: ExplorerDatasetItem | undefined, subjectKey: string) {
  const label = formatPrerequisiteCell(item, subjectKey);
  const isAlternative = isAlternativePrerequisite(item, subjectKey);
  const tooltip = prerequisiteSubjectTooltip(item, subjectKey);
  const meta = prerequisiteSubjectCellMeta(item, subjectKey);

  if (!isAlternative) {
    return <span title={tooltip}>{label}</span>;
  }

  return (
    <span className={styles.prerequisiteCellValueAlt}>
      <span>{label}</span>
      {tooltip ? <AlternativeRequirementTrigger description={tooltip} /> : null}
    </span>
  );
}

export function subjectFilterOptions(
  allItems: ExplorerDatasetItem[],
  subjectKey: string,
): Array<{ value: string; label: string; count: number }> {
  const counts = new Map<string, number>();

  allItems.forEach((item) => {
    const statuses = prerequisiteStatusesForSubject(item, subjectKey);
    if (statuses.length === 0) {
      counts.set("not_listed", (counts.get("not_listed") ?? 0) + 1);
      return;
    }
    statuses.forEach((status) => {
      counts.set(status, (counts.get(status) ?? 0) + 1);
    });
  });

  return ["required", "recommended", "optional", "not_required", "not_listed"]
    .filter((value) => (counts.get(value) ?? 0) > 0)
    .map((value) => ({
      value,
      label: formatPrerequisiteStatus(value),
      count: counts.get(value) ?? 0,
    }));
}

function prerequisiteSubjectKeys(allItems: ExplorerDatasetItem[]): string[] {
  const values = new Set<string>();
  allItems.forEach((item) => {
    item.prerequisite_subject_keys.forEach((subjectKey) => {
      if (subjectKey) {
        values.add(subjectKey);
      }
    });
  });

  return Array.from(values).sort((left, right) => {
    const leftOrder = PREREQUISITE_SUBJECT_ORDER.indexOf(left as (typeof PREREQUISITE_SUBJECT_ORDER)[number]);
    const rightOrder = PREREQUISITE_SUBJECT_ORDER.indexOf(right as (typeof PREREQUISITE_SUBJECT_ORDER)[number]);
    const safeLeft = leftOrder === -1 ? Number.MAX_SAFE_INTEGER : leftOrder;
    const safeRight = rightOrder === -1 ? Number.MAX_SAFE_INTEGER : rightOrder;
    if (safeLeft !== safeRight) {
      return safeLeft - safeRight;
    }
    return prerequisiteSubjectLabel(left).localeCompare(prerequisiteSubjectLabel(right));
  });
}

export function buildPrerequisiteSubjectDescriptors(allItems: ExplorerDatasetItem[]): ColumnDescriptor[] {
  return prerequisiteSubjectKeys(allItems).map((subjectKey) => ({
    key: subjectColumnKey(subjectKey),
    label: prerequisiteSubjectLabel(subjectKey),
    isMeaningful: () => true,
    build: (pref: ColumnPreference) => ({
      colId: subjectColumnKey(subjectKey),
      headerName: prerequisiteSubjectLabel(subjectKey),
      hide: pref.hidden,
      minWidth: 160,
      pinned: pref.pinned ?? undefined,
      valueGetter: (params) => formatPrerequisiteCell(params.data, subjectKey),
      cellRenderer: (params: ICellRendererParams<ExplorerDatasetItem>) =>
        renderPrerequisiteCell(params.data, subjectKey),
    }),
  }));
}
