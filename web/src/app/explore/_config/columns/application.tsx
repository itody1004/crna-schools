import type { ValueFormatterParams } from "ag-grid-community";

import type { ExplorerDatasetItem } from "@/shared/api";

import { formatCost, formatDate, formatGre, formatNumberValue, formatRolling } from "../../_lib/display";
import type { ColumnDescriptor } from "./types";

export const APPLICATION_COLUMN_DESCRIPTORS: ColumnDescriptor[] = [
  {
    key: "total_cost_usd",
    label: "Cost",
    isMeaningful: (item) => item.total_cost_usd !== null,
    build: (pref) => ({
      colId: "total_cost_usd",
      field: "total_cost_usd",
      headerName: "Total cost",
      hide: pref.hidden,
      minWidth: 140,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) => formatCost((params.value as number | null) ?? null),
    }),
  },
  {
    key: "gre_requirement_type",
    label: "GRE",
    isMeaningful: (item) => item.gre_requirement_type !== null,
    build: (pref) => ({
      colId: "gre_requirement_type",
      field: "gre_requirement_type",
      headerName: "GRE",
      hide: pref.hidden,
      minWidth: 150,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) =>
        formatGre((params.value as ExplorerDatasetItem["gre_requirement_type"]) ?? null),
    }),
  },
  {
    key: "gre_min_total",
    label: "GRE total",
    isMeaningful: (item) => item.gre_min_total !== null,
    build: (pref) => ({
      colId: "gre_min_total",
      field: "gre_min_total",
      headerName: "GRE total",
      hide: pref.hidden,
      width: 120,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) =>
        formatNumberValue((params.value as number | null) ?? null),
    }),
  },
  {
    key: "gre_min_verbal",
    label: "GRE verbal",
    isMeaningful: (item) => item.gre_min_verbal !== null,
    build: (pref) => ({
      colId: "gre_min_verbal",
      field: "gre_min_verbal",
      headerName: "GRE verbal",
      hide: pref.hidden,
      width: 120,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) =>
        formatNumberValue((params.value as number | null) ?? null),
    }),
  },
  {
    key: "gre_min_quantitative",
    label: "GRE quant",
    isMeaningful: (item) => item.gre_min_quantitative !== null,
    build: (pref) => ({
      colId: "gre_min_quantitative",
      field: "gre_min_quantitative",
      headerName: "GRE quant",
      hide: pref.hidden,
      width: 120,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) =>
        formatNumberValue((params.value as number | null) ?? null),
    }),
  },
  {
    key: "gre_min_writing",
    label: "GRE writing",
    isMeaningful: (item) => item.gre_min_writing !== null,
    build: (pref) => ({
      colId: "gre_min_writing",
      field: "gre_min_writing",
      headerName: "GRE writing",
      hide: pref.hidden,
      width: 120,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) =>
        formatNumberValue((params.value as number | null) ?? null),
    }),
  },
  {
    key: "gre_valid_within_years",
    label: "GRE valid years",
    isMeaningful: (item) => item.gre_valid_within_years !== null,
    build: (pref) => ({
      colId: "gre_valid_within_years",
      field: "gre_valid_within_years",
      headerName: "GRE valid years",
      hide: pref.hidden,
      width: 130,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) =>
        formatNumberValue((params.value as number | null) ?? null),
    }),
  },
  {
    key: "rolling_status",
    label: "Admission style",
    isMeaningful: (item) => item.rolling_status !== null,
    build: (pref) => ({
      colId: "rolling_status",
      field: "rolling_status",
      headerName: "Admission style",
      hide: pref.hidden,
      minWidth: 160,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) =>
        formatRolling((params.value as ExplorerDatasetItem["rolling_status"]) ?? null),
    }),
  },
  {
    key: "application_open_raw",
    label: "Open date",
    isMeaningful: (item) => Boolean(item.application_open_raw),
    build: (pref) => ({
      colId: "application_open_raw",
      field: "application_open_raw",
      headerName: "Open date",
      hide: pref.hidden,
      minWidth: 150,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) => String(params.value ?? "n/a"),
    }),
  },
  {
    key: "application_deadline_raw",
    label: "Deadline",
    isMeaningful: (item) => Boolean(item.application_deadline_raw),
    build: (pref) => ({
      colId: "application_deadline_raw",
      field: "application_deadline_raw",
      headerName: "Deadline",
      hide: pref.hidden,
      minWidth: 150,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) => String(params.value ?? "n/a"),
    }),
  },
  {
    key: "interview_start_date",
    label: "Interview start",
    isMeaningful: (item) => Boolean(item.interview_start_date),
    build: (pref) => ({
      colId: "interview_start_date",
      field: "interview_start_date",
      headerName: "Interview start",
      hide: pref.hidden,
      minWidth: 150,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) => formatDate((params.value as string | null) ?? null),
    }),
  },
  {
    key: "interview_end_date",
    label: "Interview end",
    isMeaningful: (item) => Boolean(item.interview_end_date),
    build: (pref) => ({
      colId: "interview_end_date",
      field: "interview_end_date",
      headerName: "Interview end",
      hide: pref.hidden,
      minWidth: 150,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) => formatDate((params.value as string | null) ?? null),
    }),
  },
  {
    key: "cohort_start_date",
    label: "Cohort start",
    isMeaningful: (item) => Boolean(item.cohort_start_date),
    build: (pref) => ({
      colId: "cohort_start_date",
      field: "cohort_start_date",
      headerName: "Cohort start",
      hide: pref.hidden,
      minWidth: 150,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) => formatDate((params.value as string | null) ?? null),
    }),
  },
  {
    key: "cohort_start_term",
    label: "Cohort term",
    isMeaningful: (item) => Boolean(item.cohort_start_term),
    build: (pref) => ({
      colId: "cohort_start_term",
      field: "cohort_start_term",
      headerName: "Cohort term",
      hide: pref.hidden,
      minWidth: 140,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) => String(params.value ?? "n/a"),
    }),
  },
];
