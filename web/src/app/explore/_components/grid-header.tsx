"use client";

import {
  createContext,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
  type ReactNode,
} from "react";
import { createPortal } from "react-dom";

import type { CustomHeaderProps } from "ag-grid-react";

import type { ExplorerFacetGroup } from "@/shared/api";
import type { ExplorerFilterState } from "../_lib/search-state";

import styles from "../page.module.css";

export type ArrayFilterKey =
  | "accreditationDecisions"
  | "states"
  | "degrees"
  | "greRequirements"
  | "shadowingRequirements"
  | "blsStatuses"
  | "aclsStatuses"
  | "palsStatuses"
  | "ccrnStatuses"
  | "englishWaiverStatuses"
  | "lifecycles"
  | "rollingStatuses"
  | "englishPolicies"
  | "englishExams"
  | "prerequisiteSubjects"
  | "prerequisiteStatuses";

type NumericFilterKey =
  | "gpaMax"
  | "greValidYearsMin"
  | "greMaxTotal"
  | "greMaxVerbal"
  | "greMaxQuantitative"
  | "greMaxWriting"
  | "creditHoursMax"
  | "durationMonthsMax"
  | "icuYearsMax"
  | "scienceGpaMax"
  | "shadowingHoursMax"
  | "recommendationCountMax";

type DateFilterKey =
  | "openAfter"
  | "deadlineBy"
  | "interviewStartAfter"
  | "interviewEndBy"
  | "cohortStartAfter"
  | "reviewAfter"
  | "nextReviewAfter"
  | "closureAfter"
  | "verifiedAfter";

type TextFilterKey = "cityQuery" | "startMonthQuery" | "cohortTermQuery";

type FilterKind = "query" | "text" | "facet" | "cost" | "english" | "prerequisiteSubject" | "numericMax" | "numericMin" | "dateMax" | "dateMin";

type ExplorerHeaderParams = {
  filterKind?: FilterKind;
  facetKey?: string;
  arrayKey?: ArrayFilterKey;
  numericKey?: NumericFilterKey;
  dateKey?: DateFilterKey;
  textKey?: TextFilterKey;
  inputLabel?: string;
  placeholder?: string;
  subjectKey?: string;
  subjectOptions?: readonly StaticCheckboxOption[];
  displayName?: string;
  widePanel?: boolean;
};

type ExplorerGridFilterContextValue = {
  filters: ExplorerFilterState;
  facets: Record<string, ExplorerFacetGroup>;
  isApplying: boolean;
  onUpdateFilter: <K extends keyof ExplorerFilterState>(key: K, value: ExplorerFilterState[K]) => void;
  onToggleArrayFilter: (key: ArrayFilterKey, value: string) => void;
  onTogglePrerequisiteSubjectFilter: (subjectKey: string, value: string) => void;
  onClearPrerequisiteSubjectFilter: (subjectKey: string) => void;
  onReset: () => void;
};

const ExplorerGridFilterContext = createContext<ExplorerGridFilterContextValue | null>(null);

export function ExplorerGridFilterProvider({
  children,
  value,
}: {
  children: ReactNode;
  value: ExplorerGridFilterContextValue;
}) {
  return <ExplorerGridFilterContext.Provider value={value}>{children}</ExplorerGridFilterContext.Provider>;
}

function useExplorerGridFilters(): ExplorerGridFilterContextValue {
  const context = useContext(ExplorerGridFilterContext);
  if (!context) {
    throw new Error("Explorer grid filter context is missing");
  }
  return context;
}

function cn(...values: Array<string | false | null | undefined>): string {
  return values.filter(Boolean).join(" ");
}

function formatLabel(value: string): string {
  return value.replaceAll("_", " ");
}

const PREREQUISITE_SUBJECT_STATUS_OPTIONS = [
  { value: "required", label: "Required" },
  { value: "recommended", label: "Recommended" },
  { value: "optional", label: "Optional" },
  { value: "not_required", label: "Not required" },
  { value: "not_listed", label: "Not listed" },
] as const;

type StaticCheckboxOption = {
  value: string;
  label: string;
  count?: number;
  disabled?: boolean;
};

function selectedCount(filters: ExplorerFilterState, params: ExplorerHeaderParams): number {
  switch (params.filterKind) {
    case "query":
      return Number(Boolean(filters.q.trim()));
    case "text":
      return params.textKey ? Number(Boolean(filters[params.textKey].trim())) : 0;
    case "facet":
      return params.arrayKey ? filters[params.arrayKey].length : 0;
    case "numericMax":
    case "numericMin":
      return params.numericKey ? Number(Boolean(filters[params.numericKey].trim())) : 0;
    case "dateMax":
    case "dateMin":
      return params.dateKey ? Number(Boolean(filters[params.dateKey].trim())) : 0;
    case "cost":
      return Number(Boolean(filters.costMin.trim())) + Number(Boolean(filters.costMax.trim()));
    case "english":
      return (
        filters.englishExams.length +
        Number(Boolean(filters.englishMaxOverall.trim())) +
        Number(Boolean(filters.englishMaxSpeaking.trim())) +
        Number(Boolean(filters.englishMaxWriting.trim())) +
        Number(Boolean(filters.englishMaxReading.trim())) +
        Number(Boolean(filters.englishMaxListening.trim()))
      );
    case "prerequisiteSubject":
      return params.subjectKey ? (filters.prerequisiteSubjectFilters[params.subjectKey]?.length ?? 0) : 0;
    default:
      return 0;
  }
}

function RefreshIcon() {
  return (
    <svg aria-hidden="true" fill="none" height="17" viewBox="0 0 24 24" width="17">
      <path
        d="M20 12a8 8 0 1 1-2.34-5.66M20 4v6h-6"
        stroke="currentColor"
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth="2.55"
      />
    </svg>
  );
}

export function hasAnyActiveFilters(filters: ExplorerFilterState): boolean {
  if (filters.q.trim()) return true;
  if (filters.states.length > 0) return true;
  if (filters.degrees.length > 0) return true;
  if (filters.greRequirements.length > 0) return true;
  if (filters.shadowingRequirements.length > 0) return true;
  if (filters.blsStatuses.length > 0) return true;
  if (filters.aclsStatuses.length > 0) return true;
  if (filters.palsStatuses.length > 0) return true;
  if (filters.ccrnStatuses.length > 0) return true;
  if (filters.englishWaiverStatuses.length > 0) return true;
  if (filters.accreditationDecisions.length > 0) return true;
  if (filters.lifecycles.length > 0) return true;
  if (filters.rollingStatuses.length > 0) return true;
  if (filters.englishPolicies.length > 0) return true;
  if (filters.englishExams.length > 0) return true;
  if (filters.greMaxTotal.trim()) return true;
  if (filters.greMaxVerbal.trim()) return true;
  if (filters.greMaxQuantitative.trim()) return true;
  if (filters.greMaxWriting.trim()) return true;
  if (filters.greValidYearsMin.trim()) return true;
  if (filters.gpaMax.trim()) return true;
  if (filters.creditHoursMax.trim()) return true;
  if (filters.durationMonthsMax.trim()) return true;
  if (filters.englishMaxOverall.trim()) return true;
  if (filters.englishMaxSpeaking.trim()) return true;
  if (filters.englishMaxWriting.trim()) return true;
  if (filters.englishMaxReading.trim()) return true;
  if (filters.englishMaxListening.trim()) return true;
  if (filters.scienceGpaMax.trim()) return true;
  if (filters.openAfter.trim()) return true;
  if (filters.deadlineBy.trim()) return true;
  if (filters.interviewStartAfter.trim()) return true;
  if (filters.interviewEndBy.trim()) return true;
  if (filters.cohortStartAfter.trim()) return true;
  if (filters.cohortTermQuery.trim()) return true;
  if (filters.reviewAfter.trim()) return true;
  if (filters.nextReviewAfter.trim()) return true;
  if (filters.closureAfter.trim()) return true;
  if (filters.verifiedAfter.trim()) return true;
  if (filters.cityQuery.trim()) return true;
  if (filters.startMonthQuery.trim()) return true;
  if (filters.prerequisiteSubjects.length > 0) return true;
  if (filters.prerequisiteStatuses.length > 0) return true;
  if (Object.keys(filters.prerequisiteSubjectFilters).length > 0) return true;
  if (filters.prerequisiteMode !== "any") return true;
  if (filters.icuYearsMax.trim()) return true;
  if (filters.shadowingHoursMax.trim()) return true;
  if (filters.recommendationCountMax.trim()) return true;
  if (filters.costMin.trim()) return true;
  if (filters.costMax.trim()) return true;
  if (filters.sort !== "name") return true;
  return false;
}

function FilterPopover({
  anchorRef,
  onClose,
  open,
  wide = false,
  children,
}: {
  anchorRef: React.RefObject<HTMLButtonElement | null>;
  onClose: () => void;
  open: boolean;
  wide?: boolean;
  children: ReactNode;
}) {
  const panelRef = useRef<HTMLDivElement | null>(null);
  const [position, setPosition] = useState({ left: 12, top: 12 });

  useEffect(() => {
    if (!open) {
      return;
    }

    function updatePosition(): void {
      const anchor = anchorRef.current;
      if (!anchor) {
        return;
      }
      const rect = anchor.getBoundingClientRect();
      const estimatedWidth = wide ? 720 : 360;
      const left = Math.max(12, Math.min(rect.left, window.innerWidth - estimatedWidth - 12));
      setPosition({
        left,
        top: rect.bottom + 8,
      });
    }

    function handlePointerDown(event: PointerEvent): void {
      const target = event.target as Node | null;
      if (!target) {
        return;
      }
      if (anchorRef.current?.contains(target) || panelRef.current?.contains(target)) {
        return;
      }
      onClose();
    }

    function handleKeyDown(event: KeyboardEvent): void {
      if (event.key === "Escape") {
        onClose();
      }
    }

    updatePosition();
    window.addEventListener("resize", updatePosition);
    window.addEventListener("scroll", updatePosition, true);
    document.addEventListener("pointerdown", handlePointerDown);
    document.addEventListener("keydown", handleKeyDown);

    return () => {
      window.removeEventListener("resize", updatePosition);
      window.removeEventListener("scroll", updatePosition, true);
      document.removeEventListener("pointerdown", handlePointerDown);
      document.removeEventListener("keydown", handleKeyDown);
    };
  }, [anchorRef, onClose, open, wide]);

  if (!open || typeof document === "undefined") {
    return null;
  }

  return createPortal(
    <div
      className={cn(styles.headerPopoverPanel, wide && styles.headerPopoverWide)}
      ref={panelRef}
      style={{ left: `${position.left}px`, top: `${position.top}px` }}
    >
      {children}
    </div>,
    document.body,
  );
}

function CheckboxFacetList({
  facetKey,
  arrayKey,
}: {
  facetKey: string;
  arrayKey: ArrayFilterKey;
}) {
  const { facets, filters, onToggleArrayFilter } = useExplorerGridFilters();
  const group = facets[facetKey];
  const selectedValues = filters[arrayKey];

  if (!group || group.options.length === 0) {
    return <p className={styles.emptyHint}>No facet options are available for this field.</p>;
  }

  return (
    <StaticCheckboxList
      onToggle={(value) => onToggleArrayFilter(arrayKey, value)}
      options={group.options.map((option) => ({
        count: option.count,
        disabled: !option.available && !selectedValues.includes(option.value),
        label: option.label,
        value: option.value,
      }))}
      selectedValues={selectedValues}
    />
  );
}

function StaticCheckboxList({
  options,
  selectedValues,
  onToggle,
}: {
  options: readonly StaticCheckboxOption[];
  selectedValues: readonly string[];
  onToggle: (value: string) => void;
}) {
  return (
    <div className={styles.checkboxList}>
      {options.map((option) => {
        const isSelected = selectedValues.includes(option.value);
        const isDisabled = Boolean(option.disabled) && !isSelected;

        return (
          <label
            className={cn(
              styles.checkboxItem,
              isSelected && styles.checkboxItemSelected,
              isDisabled && styles.checkboxItemDisabled,
            )}
            key={option.value}
          >
            <input
              checked={isSelected}
              disabled={isDisabled}
              onChange={() => onToggle(option.value)}
              type="checkbox"
            />
            <span className={styles.checkboxItemLabel}>{option.label}</span>
            {typeof option.count === "number" ? <span className={styles.checkboxItemCount}>{option.count}</span> : null}
          </label>
        );
      })}
    </div>
  );
}

function PopoverHeaderTools({
  meta,
}: {
  meta?: ReactNode;
}) {
  const context = useExplorerGridFilters();
  const hasAnyFilters = hasAnyActiveFilters(context.filters);

  return (
    <div className={styles.popoverHeaderTools}>
      {meta ? <span className={styles.popoverSectionMeta}>{meta}</span> : null}
      {hasAnyFilters ? (
        <div className={styles.popoverActionGroup}>
          <button
            aria-label="Reset all filters"
            className={styles.popoverActionButton}
            onClick={context.onReset}
            title="Reset all filters"
            type="button"
          >
            <RefreshIcon />
          </button>
        </div>
      ) : null}
    </div>
  );
}

function QueryPanel() {
  const { filters, isApplying, onUpdateFilter } = useExplorerGridFilters();

  return (
    <section className={styles.popoverSection}>
      <div className={styles.popoverSectionHeader}>
        <div>
          <p className="kicker">School search</p>
          <h4>Keyword lookup</h4>
        </div>
        <PopoverHeaderTools meta={isApplying ? "Updating" : "Live"} />
      </div>
      <label className={styles.filterField}>
        <span className={styles.fieldLabel}>School, program, city, alias</span>
        <input
          autoFocus
          onChange={(event) => onUpdateFilter("q", event.target.value)}
          placeholder="Wake Forest, Pittsburgh, Orlando..."
          value={filters.q}
        />
      </label>
    </section>
  );
}

function TextPanel({
  textKey,
  title,
  inputLabel,
  placeholder,
}: {
  textKey: TextFilterKey;
  title: string;
  inputLabel?: string;
  placeholder?: string;
}) {
  const { filters, onUpdateFilter } = useExplorerGridFilters();

  return (
    <section className={styles.popoverSection}>
      <div className={styles.popoverSectionHeader}>
        <div>
          <p className="kicker">Column filter</p>
          <h4>{title}</h4>
        </div>
        <PopoverHeaderTools />
      </div>
      <label className={styles.filterField}>
        <span className={styles.fieldLabel}>{inputLabel ?? "Contains"}</span>
        <input
          autoFocus
          onChange={(event) => onUpdateFilter(textKey, event.target.value)}
          placeholder={placeholder ?? "Type to filter"}
          value={filters[textKey]}
        />
      </label>
    </section>
  );
}

function CostPanel() {
  const { filters, onUpdateFilter } = useExplorerGridFilters();

  return (
    <section className={styles.popoverSection}>
      <div className={styles.popoverSectionHeader}>
        <div>
          <p className="kicker">Admissions</p>
          <h4>Cost range</h4>
        </div>
        <PopoverHeaderTools />
      </div>
      <div className={styles.scoreGrid}>
        <label className={styles.filterField}>
          <span className={styles.fieldLabel}>Min USD</span>
          <input
            inputMode="numeric"
            onChange={(event) => onUpdateFilter("costMin", event.target.value)}
            placeholder="0"
            value={filters.costMin}
          />
        </label>
        <label className={styles.filterField}>
          <span className={styles.fieldLabel}>Max USD</span>
          <input
            inputMode="numeric"
            onChange={(event) => onUpdateFilter("costMax", event.target.value)}
            placeholder="200000"
            value={filters.costMax}
          />
        </label>
      </div>
    </section>
  );
}

function NumericPanel({
  numericKey,
  title,
  inputLabel,
  placeholder,
  kicker,
}: {
  numericKey: NumericFilterKey;
  title: string;
  inputLabel?: string;
  placeholder?: string;
  kicker?: string;
}) {
  const { filters, onUpdateFilter } = useExplorerGridFilters();

  return (
    <section className={styles.popoverSection}>
      <div className={styles.popoverSectionHeader}>
        <div>
          <p className="kicker">{kicker ?? "Structured value"}</p>
          <h4>{title}</h4>
        </div>
        <PopoverHeaderTools />
      </div>
      <label className={styles.filterField}>
        <span className={styles.fieldLabel}>{inputLabel ?? "Max value"}</span>
        <input
          autoFocus
          inputMode="decimal"
          onChange={(event) => onUpdateFilter(numericKey, event.target.value)}
          placeholder={placeholder ?? "e.g. 150"}
          value={filters[numericKey]}
        />
      </label>
    </section>
  );
}

function DatePanel({
  dateKey,
  title,
  inputLabel,
  kicker,
}: {
  dateKey: DateFilterKey;
  title: string;
  inputLabel?: string;
  kicker?: string;
}) {
  const { filters, onUpdateFilter } = useExplorerGridFilters();

  return (
    <section className={styles.popoverSection}>
      <div className={styles.popoverSectionHeader}>
        <div>
          <p className="kicker">{kicker ?? "Structured value"}</p>
          <h4>{title}</h4>
        </div>
        <PopoverHeaderTools />
      </div>
      <label className={styles.filterField}>
        <span className={styles.fieldLabel}>{inputLabel ?? "On or before"}</span>
        <input
          autoFocus
          onChange={(event) => onUpdateFilter(dateKey, event.target.value)}
          type="date"
          value={filters[dateKey]}
        />
      </label>
    </section>
  );
}

function EnglishPanel() {
  const { filters, onUpdateFilter } = useExplorerGridFilters();

  return (
    <div className={styles.popoverGrid}>
      <section className={styles.popoverSection}>
        <div className={styles.popoverSectionHeader}>
          <div>
            <p className="kicker">English</p>
            <h4>Accepted exams</h4>
          </div>
          <PopoverHeaderTools />
        </div>
        <CheckboxFacetList arrayKey="englishExams" facetKey="english_exams" />
      </section>

      <section className={styles.popoverSection}>
        <div className={styles.popoverSectionHeader}>
          <div>
            <p className="kicker">Score caps</p>
            <h4>Exam ceilings</h4>
          </div>
        </div>
        <div className={styles.scoreGrid}>
          <label className={styles.filterField}>
            <span className={styles.fieldLabel}>Overall</span>
            <input
              inputMode="decimal"
              onChange={(event) => onUpdateFilter("englishMaxOverall", event.target.value)}
              placeholder="e.g. 90"
              value={filters.englishMaxOverall}
            />
          </label>
          <label className={styles.filterField}>
            <span className={styles.fieldLabel}>Speaking</span>
            <input
              inputMode="decimal"
              onChange={(event) => onUpdateFilter("englishMaxSpeaking", event.target.value)}
              placeholder="e.g. 20"
              value={filters.englishMaxSpeaking}
            />
          </label>
          <label className={styles.filterField}>
            <span className={styles.fieldLabel}>Writing</span>
            <input
              inputMode="decimal"
              onChange={(event) => onUpdateFilter("englishMaxWriting", event.target.value)}
              placeholder="e.g. 20"
              value={filters.englishMaxWriting}
            />
          </label>
          <label className={styles.filterField}>
            <span className={styles.fieldLabel}>Reading</span>
            <input
              inputMode="decimal"
              onChange={(event) => onUpdateFilter("englishMaxReading", event.target.value)}
              placeholder="e.g. 20"
              value={filters.englishMaxReading}
            />
          </label>
          <label className={styles.filterField}>
            <span className={styles.fieldLabel}>Listening</span>
            <input
              inputMode="decimal"
              onChange={(event) => onUpdateFilter("englishMaxListening", event.target.value)}
              placeholder="e.g. 20"
              value={filters.englishMaxListening}
            />
          </label>
        </div>
      </section>
    </div>
  );
}

function PrerequisiteSubjectPanel({
  subjectKey,
  title,
  options,
}: {
  subjectKey: string;
  title: string;
  options?: readonly StaticCheckboxOption[];
}) {
  const { filters, onTogglePrerequisiteSubjectFilter } = useExplorerGridFilters();
  const selected = filters.prerequisiteSubjectFilters[subjectKey] ?? [];
  const resolvedOptions = options && options.length > 0 ? options : PREREQUISITE_SUBJECT_STATUS_OPTIONS;

  return (
    <section className={styles.popoverSection}>
      <div className={styles.popoverSectionHeader}>
        <div>
          <p className="kicker">Prerequisite column</p>
          <h4>{title}</h4>
        </div>
        <PopoverHeaderTools meta={`${selected.length} selected`} />
      </div>

      <StaticCheckboxList
        onToggle={(value) => onTogglePrerequisiteSubjectFilter(subjectKey, value)}
        options={resolvedOptions}
        selectedValues={selected}
      />
    </section>
  );
}

function FacetPanel({
  arrayKey,
  facetKey,
  title,
}: {
  arrayKey: ArrayFilterKey;
  facetKey: string;
  title: string;
}) {
  return (
    <section className={styles.popoverSection}>
      <div className={styles.popoverSectionHeader}>
        <div>
          <p className="kicker">Facet filter</p>
          <h4>{title}</h4>
        </div>
        <PopoverHeaderTools />
      </div>
      <CheckboxFacetList arrayKey={arrayKey} facetKey={facetKey} />
    </section>
  );
}

function PanelContent(params: ExplorerHeaderParams) {
  switch (params.filterKind) {
    case "query":
      return <QueryPanel />;
    case "text":
      if (!params.textKey) {
        return null;
      }
      return (
        <TextPanel
          inputLabel={params.inputLabel}
          placeholder={params.placeholder}
          textKey={params.textKey}
          title={params.displayName ?? formatLabel(params.textKey)}
        />
      );
    case "cost":
      return <CostPanel />;
    case "numericMax":
    case "numericMin":
      if (!params.numericKey) {
        return null;
      }
      return (
        <NumericPanel
          inputLabel={params.inputLabel}
          kicker={params.filterKind === "numericMin" ? "Minimum accepted" : "Structured value"}
          numericKey={params.numericKey}
          placeholder={params.placeholder}
          title={params.displayName ?? formatLabel(params.numericKey)}
        />
      );
    case "dateMax":
    case "dateMin":
      if (!params.dateKey) {
        return null;
      }
      return (
        <DatePanel
          dateKey={params.dateKey}
          inputLabel={params.inputLabel}
          kicker={params.filterKind === "dateMin" ? "Date floor" : "Structured value"}
          title={params.displayName ?? formatLabel(params.dateKey)}
        />
      );
    case "english":
      return <EnglishPanel />;
    case "prerequisiteSubject":
      if (!params.subjectKey) {
        return null;
      }
      return (
        <PrerequisiteSubjectPanel
          options={params.subjectOptions}
          subjectKey={params.subjectKey}
          title={params.displayName ?? params.subjectKey}
        />
      );
    case "facet":
      if (!params.arrayKey || !params.facetKey) {
        return null;
      }
      return <FacetPanel arrayKey={params.arrayKey} facetKey={params.facetKey} title={params.displayName ?? formatLabel(params.facetKey)} />;
    default:
      return null;
  }
}

export default function ExplorerGridHeader(props: CustomHeaderProps & ExplorerHeaderParams) {
  const [open, setOpen] = useState(false);
  const anchorRef = useRef<HTMLButtonElement | null>(null);
  const { filters } = useExplorerGridFilters();
  const activeCount = useMemo(() => selectedCount(filters, props), [filters, props]);
  const sortState = props.column.getSort();

  return (
    <>
      <div className={styles.gridHeaderCell}>
        <button
          className={styles.gridHeaderLabel}
          onClick={() => {
            if (props.enableSorting) {
              props.progressSort(false);
            }
          }}
          type="button"
        >
          <span>{props.displayName}</span>
          {sortState ? <span className={styles.gridHeaderSort}>{sortState === "asc" ? "↑" : "↓"}</span> : null}
        </button>

        {props.filterKind ? (
          <button
            aria-label={`${props.displayName} filters`}
            className={cn(styles.gridHeaderTrigger, activeCount > 0 && styles.gridHeaderTriggerActive)}
            onClick={() => setOpen((current) => !current)}
            ref={anchorRef}
            type="button"
          >
            {activeCount > 0 ? activeCount : "•••"}
          </button>
        ) : null}
      </div>

      <FilterPopover
        anchorRef={anchorRef}
        onClose={() => setOpen(false)}
        open={open}
        wide={props.widePanel}
      >
        <PanelContent {...props} />
      </FilterPopover>
    </>
  );
}
