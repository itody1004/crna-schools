"use client";

import { useMemo, useRef, useState } from "react";

import { AgGridReact } from "ag-grid-react";
import {
  AllCommunityModule,
  ModuleRegistry,
  type ColDef,
  type ColGroupDef,
  type SelectionChangedEvent,
} from "ag-grid-community";

import type { ExplorerDatasetItem, ExplorerFacetGroup } from "@/shared/api";

import {
  buildColumnDescriptors,
  buildInitialPreferences,
  GRID_THEME,
  groupMetaForColumnKey,
  GROUP_LAYOUT,
  isColumnMeaningful,
  subjectFilterOptions,
  type ColumnKey,
  type PinDirection,
} from "../_config/table-columns";
import type { ExplorerFilterState } from "../_lib/search-state";
import {
  deleteExplorePersonalPreset,
  hasExplorePersonalPreset,
  loadExplorePersonalPreset,
  saveExplorePersonalPreset,
} from "../_lib/view-preset";
import ExplorerDetailPane from "./detail-pane";
import ExplorerGridHeader, {
  ExplorerGridFilterProvider,
  hasAnyActiveFilters,
  type ArrayFilterKey,
} from "./grid-header";
import styles from "../page.module.css";

ModuleRegistry.registerModules([AllCommunityModule]);

type Props = {
  allItems: ExplorerDatasetItem[];
  items: ExplorerDatasetItem[];
  facets: Record<string, ExplorerFacetGroup>;
  filters: ExplorerFilterState;
  onUpdateFilter: <K extends keyof ExplorerFilterState>(key: K, value: ExplorerFilterState[K]) => void;
  onReplaceFilters: (filters: ExplorerFilterState) => void;
  onToggleArrayFilter: (key: ArrayFilterKey, value: string) => void;
  onTogglePrerequisiteSubjectFilter: (subjectKey: string, value: string) => void;
  onClearPrerequisiteSubjectFilter: (subjectKey: string) => void;
  onReset: () => void;
};

function EmptyResultsOverlay() {
  return (
    <div className={styles.emptyState}>
      No schools matched the current filters. Adjust the header filters or reset them to continue.
    </div>
  );
}

export default function ExplorerResultsTable({
  allItems,
  items,
  facets,
  filters,
  onUpdateFilter,
  onReplaceFilters,
  onToggleArrayFilter,
  onTogglePrerequisiteSubjectFilter,
  onClearPrerequisiteSubjectFilter,
  onReset,
}: Props) {
  const [selectedRowId, setSelectedRowId] = useState<string | null>(items[0]?.id ?? null);
  const [showColumnPanel, setShowColumnPanel] = useState(false);
  const [columnQuery, setColumnQuery] = useState("");
  const [hasSavedPreset, setHasSavedPreset] = useState(false);
  const presetMenuRef = useRef<HTMLDetailsElement | null>(null);
  const allColumnDescriptors = useMemo(() => buildColumnDescriptors(allItems), [allItems]);
  const [columnPreferences, setColumnPreferences] = useState(() => buildInitialPreferences(allColumnDescriptors));

  const columnDefs = useMemo<Array<ColDef<ExplorerDatasetItem> | ColGroupDef<ExplorerDatasetItem>>>(() => {
    const headerLookup: Partial<Record<ColumnKey, ColDef<ExplorerDatasetItem>["headerComponentParams"]>> = {
      school_name: { filterKind: "query" },
      location: {
        filterKind: "text",
        textKey: "cityQuery",
        displayName: "City",
        inputLabel: "City contains",
        placeholder: "Orlando, Pittsburgh...",
      },
      credit_hours: {
        filterKind: "numericMax",
        numericKey: "creditHoursMax",
        displayName: "Credits",
        placeholder: "e.g. 90",
      },
      duration_months: {
        filterKind: "numericMax",
        numericKey: "durationMonthsMax",
        displayName: "Duration",
        placeholder: "e.g. 36",
      },
      starting_month: {
        filterKind: "text",
        textKey: "startMonthQuery",
        displayName: "Start month",
        inputLabel: "Month contains",
        placeholder: "May, August...",
      },
      state: { arrayKey: "states", facetKey: "states", filterKind: "facet" },
      degree_type: { arrayKey: "degrees", facetKey: "degrees", filterKind: "facet" },
      crna_lifecycle_status: { arrayKey: "lifecycles", facetKey: "lifecycles", filterKind: "facet" },
      rolling_status: { arrayKey: "rollingStatuses", facetKey: "rolling_statuses", filterKind: "facet" },
      gre_requirement_type: { arrayKey: "greRequirements", facetKey: "gre_requirements", filterKind: "facet" },
      application_open_raw: {
        filterKind: "dateMin",
        dateKey: "openAfter",
        displayName: "Open date",
        inputLabel: "On or after",
      },
      application_deadline_raw: {
        filterKind: "dateMax",
        dateKey: "deadlineBy",
        displayName: "Deadline",
        inputLabel: "On or before",
      },
      interview_start_date: {
        filterKind: "dateMin",
        dateKey: "interviewStartAfter",
        displayName: "Interview start",
        inputLabel: "On or after",
      },
      interview_end_date: {
        filterKind: "dateMax",
        dateKey: "interviewEndBy",
        displayName: "Interview end",
        inputLabel: "On or before",
      },
      cohort_start_date: {
        filterKind: "dateMin",
        dateKey: "cohortStartAfter",
        displayName: "Cohort start",
        inputLabel: "On or after",
      },
      cohort_start_term: {
        filterKind: "text",
        textKey: "cohortTermQuery",
        displayName: "Cohort term",
        inputLabel: "Term contains",
        placeholder: "Fall, Spring...",
      },
      gpa_min: { filterKind: "numericMax", numericKey: "gpaMax", displayName: "GPA min", placeholder: "e.g. 3.25" },
      gre_valid_within_years: {
        filterKind: "numericMin",
        numericKey: "greValidYearsMin",
        displayName: "GRE valid years",
        inputLabel: "At least",
        placeholder: "e.g. 5",
      },
      gre_min_total: { filterKind: "numericMax", numericKey: "greMaxTotal", displayName: "GRE total", placeholder: "e.g. 300" },
      gre_min_verbal: { filterKind: "numericMax", numericKey: "greMaxVerbal", displayName: "GRE verbal", placeholder: "e.g. 150" },
      gre_min_quantitative: { filterKind: "numericMax", numericKey: "greMaxQuantitative", displayName: "GRE quant", placeholder: "e.g. 150" },
      gre_min_writing: { filterKind: "numericMax", numericKey: "greMaxWriting", displayName: "GRE writing", placeholder: "e.g. 4.0" },
      total_cost_usd: { filterKind: "cost" },
      science_gpa_min: { filterKind: "numericMax", numericKey: "scienceGpaMax", displayName: "Science GPA", placeholder: "e.g. 3.5" },
      icu_years_min: { filterKind: "numericMax", numericKey: "icuYearsMax", displayName: "ICU years", placeholder: "e.g. 2" },
      shadowing_status: { arrayKey: "shadowingRequirements", facetKey: "shadowing_requirements", filterKind: "facet" },
      shadowing_hours: { filterKind: "numericMax", numericKey: "shadowingHoursMax", displayName: "Shadow hrs", placeholder: "e.g. 8" },
      recommendation_count: { filterKind: "numericMax", numericKey: "recommendationCountMax", displayName: "Recommendations", placeholder: "e.g. 3" },
      english_requirement_status: { arrayKey: "englishPolicies", facetKey: "english_policies", filterKind: "facet" },
      english_exam_keys: { filterKind: "english", widePanel: true },
      english_has_waiver: {
        arrayKey: "englishWaiverStatuses",
        facetKey: "english_waiver_statuses",
        filterKind: "facet",
        displayName: "Waiver",
      },
      accreditation_decision: {
        arrayKey: "accreditationDecisions",
        facetKey: "accreditation_decisions",
        filterKind: "facet",
        displayName: "COA decision",
      },
      accreditation_dlr_date: {
        filterKind: "dateMin",
        dateKey: "reviewAfter",
        displayName: "Last review",
        inputLabel: "On or after",
      },
      accreditation_nrd_date: {
        filterKind: "dateMin",
        dateKey: "nextReviewAfter",
        displayName: "Next review",
        inputLabel: "On or after",
      },
      closure_effective_date: {
        filterKind: "dateMin",
        dateKey: "closureAfter",
        displayName: "Closure date",
        inputLabel: "On or after",
      },
      bls_status: { arrayKey: "blsStatuses", facetKey: "bls_statuses", filterKind: "facet", displayName: "BLS" },
      acls_status: { arrayKey: "aclsStatuses", facetKey: "acls_statuses", filterKind: "facet", displayName: "ACLS" },
      pals_status: { arrayKey: "palsStatuses", facetKey: "pals_statuses", filterKind: "facet", displayName: "PALS" },
      ccrn_status: { arrayKey: "ccrnStatuses", facetKey: "ccrn_statuses", filterKind: "facet", displayName: "CCRN" },
      last_verified_at: {
        filterKind: "dateMin",
        dateKey: "verifiedAfter",
        displayName: "Verified",
        inputLabel: "On or after",
      },
    };

    allColumnDescriptors
      .filter((descriptor) => descriptor.key.startsWith("prerequisite__"))
      .forEach((descriptor) => {
        const subjectKey = descriptor.key.replace("prerequisite__", "");
        headerLookup[descriptor.key] = {
          filterKind: "prerequisiteSubject",
          subjectKey,
          subjectOptions: subjectFilterOptions(allItems, subjectKey),
        };
      });

    const subgroupOrder = GROUP_LAYOUT.flatMap((section) => section.subgroups);

    return subgroupOrder
      .map((subgroup) => {
        const children = allColumnDescriptors
          .filter((descriptor) => groupMetaForColumnKey(descriptor.key).subgroup === subgroup)
          .map((descriptor) => {
            const pref = columnPreferences[descriptor.key];
            const colDef = descriptor.build({
              hidden: pref?.hidden ?? false,
              pinned: pref?.pinned ?? null,
            });
            const headerConfig = headerLookup[descriptor.key];
            if (headerConfig) {
              colDef.headerComponent = ExplorerGridHeader;
              colDef.headerComponentParams = headerConfig;
            }
            return colDef;
          });

        if (children.length === 0) {
          return null;
        }

        return {
          headerName: subgroup,
          marryChildren: false,
          children,
        } satisfies ColGroupDef<ExplorerDatasetItem>;
      })
      .filter(Boolean) as Array<ColDef<ExplorerDatasetItem> | ColGroupDef<ExplorerDatasetItem>>;
  }, [allColumnDescriptors, allItems, columnPreferences]);

  const filteredDescriptors = useMemo(() => {
    const normalized = columnQuery.trim().toLowerCase();
    if (!normalized) {
      return allColumnDescriptors;
    }
    return allColumnDescriptors.filter((descriptor) => {
      const meta = groupMetaForColumnKey(descriptor.key);
      return (
        descriptor.label.toLowerCase().includes(normalized) ||
        meta.section.toLowerCase().includes(normalized) ||
        meta.subgroup.toLowerCase().includes(normalized)
      );
    });
  }, [allColumnDescriptors, columnQuery]);

  const selectedRow = useMemo(() => {
    if (!items.length) {
      return null;
    }
    return items.find((item) => item.id === selectedRowId) ?? items[0] ?? null;
  }, [items, selectedRowId]);

  const hasActiveFilters = useMemo(() => hasAnyActiveFilters(filters), [filters]);
  const totalCount = allItems.length;
  const matchedCount = items.length;
  const hiddenCount = Math.max(totalCount - matchedCount, 0);

  function updateVisibility(key: ColumnKey, hidden: boolean): void {
    setColumnPreferences((current) => ({
      ...current,
      [key]: {
        ...current[key],
        hidden,
      },
    }));
  }

  function updatePin(key: ColumnKey, pinned: PinDirection): void {
    setColumnPreferences((current) => ({
      ...current,
      [key]: {
        ...current[key],
        pinned,
      },
    }));
  }

  function resetColumns(): void {
    setColumnPreferences(buildInitialPreferences(allColumnDescriptors));
    setColumnQuery("");
  }

  function closePresetMenu(): void {
    presetMenuRef.current?.removeAttribute("open");
  }

  function savePersonalPreset(): void {
    saveExplorePersonalPreset({
      filters,
      columns: columnPreferences,
    });
    setHasSavedPreset(true);
    closePresetMenu();
  }

  function loadPersonalPreset(): void {
    const preset = loadExplorePersonalPreset(allColumnDescriptors);
    if (!preset) {
      setHasSavedPreset(false);
      closePresetMenu();
      return;
    }
    onReplaceFilters(preset.filters);
    setColumnPreferences(preset.columns);
    setColumnQuery("");
    setHasSavedPreset(true);
    closePresetMenu();
  }

  function deletePersonalPreset(): void {
    deleteExplorePersonalPreset();
    setHasSavedPreset(false);
    closePresetMenu();
  }

  function handleSelectionChanged(event: SelectionChangedEvent<ExplorerDatasetItem>): void {
    setSelectedRowId(event.api.getSelectedRows()[0]?.id ?? null);
  }

  return (
    <ExplorerGridFilterProvider
      value={{
        facets,
        filters,
        isApplying: false,
        onReset,
        onToggleArrayFilter,
        onTogglePrerequisiteSubjectFilter,
        onClearPrerequisiteSubjectFilter,
        onUpdateFilter,
      }}
    >
      <div className={styles.resultsTableShell}>
        <div className={styles.resultsTableHeader}>
          <div className={styles.resultsTableIntro}>
            <p className="kicker">Requirement matrix</p>
            <h2 className={styles.resultsTableTitle}>Column filters, one working view</h2>
            <p className={styles.resultsTableSubtitle}>
              Filter from the header row, compare rows in place, and keep one personal view stored in this browser.
            </p>
            <p className={styles.resultsTableMeta}>
              {hasActiveFilters ? `${matchedCount} shown of ${totalCount}` : `${totalCount} programs`}
              {hasActiveFilters && hiddenCount > 0 ? <span>{hiddenCount} hidden</span> : null}
            </p>
          </div>
          <div className={styles.resultsTableActions}>
            <details
              className={styles.utilityPopover}
              onToggle={(event) => {
                const isOpen = (event.currentTarget as HTMLDetailsElement).open;
                if (isOpen) {
                  setHasSavedPreset(hasExplorePersonalPreset());
                }
              }}
              ref={presetMenuRef}
            >
              <summary className={styles.secondaryButton}>
                My view
                {hasSavedPreset ? <span className={styles.utilityPopoverDot} /> : null}
              </summary>
              <div className={styles.utilityPopoverPanel}>
                <p className={styles.utilityPopoverLabel}>Stored in this browser only.</p>
                <button className={styles.utilityPopoverAction} onClick={savePersonalPreset} type="button">
                  Save current view
                </button>
                <button
                  className={styles.utilityPopoverAction}
                  disabled={!hasSavedPreset}
                  onClick={loadPersonalPreset}
                  type="button"
                >
                  Load saved view
                </button>
                <button
                  className={styles.utilityPopoverAction}
                  disabled={!hasSavedPreset}
                  onClick={deletePersonalPreset}
                  type="button"
                >
                  Delete saved view
                </button>
              </div>
            </details>
            <button className={styles.secondaryButton} onClick={() => setShowColumnPanel((current) => !current)} type="button">
              {showColumnPanel ? "Close columns" : "Columns"}
            </button>
            {hasActiveFilters ? (
              <button className={styles.secondaryButton} onClick={onReset} type="button">
                Reset filters
              </button>
            ) : null}
          </div>
        </div>

        <div className={styles.tableLayout}>
          {showColumnPanel ? (
            <aside className={styles.columnPanel}>
              <div className={styles.columnPanelHeader}>
                <div>
                  <p className="kicker">Columns</p>
                  <h3 className={styles.columnPanelTitle}>Show, hide, and pin fields</h3>
                </div>
                <button className={styles.secondaryButton} onClick={resetColumns} type="button">
                  Reset
                </button>
              </div>

              <label className={styles.filterField}>
                <span className={styles.fieldLabel}>Find a column</span>
                <input
                  onChange={(event) => setColumnQuery(event.target.value)}
                  placeholder="School, GRE, English..."
                  value={columnQuery}
                />
              </label>

              <div className={styles.columnList}>
                {filteredDescriptors.map((descriptor) => {
                  const pref = columnPreferences[descriptor.key];
                  const hasData = isColumnMeaningful(descriptor.key, items, allColumnDescriptors);
                  const meta = groupMetaForColumnKey(descriptor.key);
                  return (
                    <div className={styles.columnRow} key={descriptor.key}>
                      <div>
                        <strong>{descriptor.label}</strong>
                        <span>
                          {meta.section} · {meta.subgroup}
                          {!hasData ? " · no current data" : ""}
                        </span>
                      </div>
                      <div className={styles.columnControls}>
                        <label className={styles.toggleLabel}>
                          <input
                            checked={!pref.hidden}
                            onChange={(event) => updateVisibility(descriptor.key, !event.target.checked)}
                            type="checkbox"
                          />
                          visible
                        </label>
                        <select
                          onChange={(event) => updatePin(descriptor.key, (event.target.value || null) as PinDirection)}
                          value={pref.pinned ?? ""}
                        >
                          <option value="">Default</option>
                          <option value="left">Pin left</option>
                          <option value="right">Pin right</option>
                        </select>
                      </div>
                    </div>
                  );
                })}
              </div>
            </aside>
          ) : null}

          <div className={styles.gridArea}>
            <div className={styles.gridViewport}>
              <AgGridReact<ExplorerDatasetItem>
                animateRows
                columnDefs={columnDefs}
                defaultColDef={{
                  minWidth: 120,
                  resizable: true,
                  sortable: true,
                }}
                groupHeaderHeight={44}
                headerHeight={56}
                noRowsOverlayComponent={EmptyResultsOverlay}
                onSelectionChanged={handleSelectionChanged}
                rowData={items}
                rowHeight={44}
                rowSelection="single"
                suppressRowClickSelection={false}
                theme={GRID_THEME}
              />
            </div>
          </div>

          <ExplorerDetailPane selectedRow={selectedRow} />
        </div>
      </div>
    </ExplorerGridFilterProvider>
  );
}
