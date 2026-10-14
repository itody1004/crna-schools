"use client";

import { useEffect, useMemo, useState } from "react";

import type { ExplorerDatasetItem } from "@/shared/api";
import { buildExplorerQuery, DEFAULT_EXPLORER_FILTERS, type ExplorerFilterState } from "../_lib/search-state";
import { deriveExplorerState } from "../_lib/engine";

import ExplorerResultsTable from "./results-table";
import type { ArrayFilterKey } from "./grid-header";

type Props = {
  allItems: ExplorerDatasetItem[];
  initialFilters: ExplorerFilterState;
};

function replaceHistory(filters: ExplorerFilterState): void {
  if (typeof window === "undefined") {
    return;
  }
  const query = buildExplorerQuery(filters).toString();
  const nextUrl = query ? `/explore?${query}` : "/explore";
  window.history.replaceState(null, "", nextUrl);
}

export default function ExplorerWorkspace({
  allItems,
  initialFilters,
}: Props) {
  const [filters, setFilters] = useState(initialFilters);
  const derived = useMemo(() => deriveExplorerState(allItems, filters), [allItems, filters]);

  useEffect(() => {
    replaceHistory(filters);
  }, [filters]);

  function updateFilter<K extends keyof ExplorerFilterState>(key: K, value: ExplorerFilterState[K]): void {
    setFilters((current) => ({
      ...current,
      [key]: value,
    }));
  }

  function toggleArrayFilter(key: ArrayFilterKey, value: string): void {
    setFilters((current) => {
      const existing = current[key];
      const next = existing.includes(value)
        ? existing.filter((item) => item !== value)
        : [...existing, value];
      return {
        ...current,
        [key]: next,
      };
    });
  }

  function togglePrerequisiteSubjectFilter(subjectKey: string, value: string): void {
    setFilters((current) => {
      const existing = current.prerequisiteSubjectFilters[subjectKey] ?? [];
      const next = existing.includes(value)
        ? existing.filter((item) => item !== value)
        : [...existing, value];
      const nextFilters = { ...current.prerequisiteSubjectFilters };
      if (next.length > 0) {
        nextFilters[subjectKey] = next;
      } else {
        delete nextFilters[subjectKey];
      }
      return {
        ...current,
        prerequisiteSubjectFilters: nextFilters,
      };
    });
  }

  function clearPrerequisiteSubjectFilter(subjectKey: string): void {
    setFilters((current) => {
      if (!current.prerequisiteSubjectFilters[subjectKey]) {
        return current;
      }
      const nextFilters = { ...current.prerequisiteSubjectFilters };
      delete nextFilters[subjectKey];
      return {
        ...current,
        prerequisiteSubjectFilters: nextFilters,
      };
    });
  }

  function resetFilters(): void {
    setFilters(DEFAULT_EXPLORER_FILTERS);
  }

  return (
    <ExplorerResultsTable
      facets={derived.facets}
      filters={filters}
      allItems={allItems}
        items={derived.items}
      onReplaceFilters={setFilters}
      onReset={resetFilters}
      onToggleArrayFilter={toggleArrayFilter}
      onTogglePrerequisiteSubjectFilter={togglePrerequisiteSubjectFilter}
      onClearPrerequisiteSubjectFilter={clearPrerequisiteSubjectFilter}
      onUpdateFilter={updateFilter}
    />
  );
}
