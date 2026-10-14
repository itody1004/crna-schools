import type { ValueFormatterParams } from "ag-grid-community";

import type { ExplorerDatasetItem } from "@/shared/api";

import { formatExamList, formatNumberValue, formatRequirement } from "../../_lib/display";
import type { ColumnDescriptor } from "./types";

export const ELIGIBILITY_COLUMN_DESCRIPTORS: ColumnDescriptor[] = [
  {
    key: "gpa_min",
    label: "GPA min",
    isMeaningful: (item) => item.gpa_min !== null,
    build: (pref) => ({
      colId: "gpa_min",
      field: "gpa_min",
      headerName: "GPA min",
      hide: pref.hidden,
      width: 120,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) => String(params.value ?? "n/a"),
    }),
  },
  {
    key: "science_gpa_min",
    label: "Science GPA",
    isMeaningful: (item) => item.science_gpa_min !== null,
    build: (pref) => ({
      colId: "science_gpa_min",
      field: "science_gpa_min",
      headerName: "Science GPA",
      hide: pref.hidden,
      width: 130,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) =>
        formatNumberValue((params.value as number | null) ?? null),
    }),
  },
  {
    key: "icu_years_min",
    label: "ICU years",
    isMeaningful: (item) => item.icu_years_min !== null,
    build: (pref) => ({
      colId: "icu_years_min",
      field: "icu_years_min",
      headerName: "ICU years",
      hide: pref.hidden,
      width: 120,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) => String(params.value ?? "n/a"),
    }),
  },
  {
    key: "shadowing_status",
    label: "Shadowing",
    isMeaningful: (item) => item.shadowing_status !== null,
    build: (pref) => ({
      colId: "shadowing_status",
      field: "shadowing_status",
      headerName: "Shadowing",
      hide: pref.hidden,
      minWidth: 140,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) =>
        formatRequirement((params.value as string | null) ?? null),
    }),
  },
  {
    key: "shadowing_hours",
    label: "Shadow hrs",
    isMeaningful: (item) => item.shadowing_hours !== null,
    build: (pref) => ({
      colId: "shadowing_hours",
      field: "shadowing_hours",
      headerName: "Shadow hrs",
      hide: pref.hidden,
      width: 120,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) =>
        formatNumberValue((params.value as number | null) ?? null),
    }),
  },
  {
    key: "recommendation_count",
    label: "Recommendations",
    isMeaningful: (item) => item.recommendation_count !== null,
    build: (pref) => ({
      colId: "recommendation_count",
      field: "recommendation_count",
      headerName: "Recommendations",
      hide: pref.hidden,
      width: 150,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) =>
        formatNumberValue((params.value as number | null) ?? null),
    }),
  },
  {
    key: "english_requirement_status",
    label: "English policy",
    isMeaningful: (item) => Boolean(item.english_requirement_status),
    build: (pref) => ({
      colId: "english_requirement_status",
      field: "english_requirement_status",
      headerName: "English policy",
      hide: pref.hidden,
      minWidth: 150,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) => String(params.value ?? "unknown"),
    }),
  },
  {
    key: "english_exam_keys",
    label: "Accepted exams",
    isMeaningful: (item) => item.english_exam_keys.length > 0,
    build: (pref) => ({
      colId: "english_exam_keys",
      headerName: "Accepted exams",
      hide: pref.hidden,
      minWidth: 220,
      pinned: pref.pinned ?? undefined,
      valueGetter: (params) => formatExamList(params.data?.english_exam_keys ?? []),
    }),
  },
  {
    key: "english_has_waiver",
    label: "Waiver",
    isMeaningful: (item) => item.english_has_waiver,
    build: (pref) => ({
      colId: "english_has_waiver",
      headerName: "Waiver",
      hide: pref.hidden,
      minWidth: 130,
      pinned: pref.pinned ?? undefined,
      valueGetter: (params) => (params.data?.english_has_waiver ? "Waiver available" : "No waiver"),
    }),
  },
  {
    key: "bls_status",
    label: "BLS",
    isMeaningful: (item) => item.bls_status !== null,
    build: (pref) => ({
      colId: "bls_status",
      field: "bls_status",
      headerName: "BLS",
      hide: pref.hidden,
      width: 120,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) =>
        formatRequirement((params.value as string | null) ?? null),
    }),
  },
  {
    key: "acls_status",
    label: "ACLS",
    isMeaningful: (item) => item.acls_status !== null,
    build: (pref) => ({
      colId: "acls_status",
      field: "acls_status",
      headerName: "ACLS",
      hide: pref.hidden,
      width: 120,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) =>
        formatRequirement((params.value as string | null) ?? null),
    }),
  },
  {
    key: "pals_status",
    label: "PALS",
    isMeaningful: (item) => item.pals_status !== null,
    build: (pref) => ({
      colId: "pals_status",
      field: "pals_status",
      headerName: "PALS",
      hide: pref.hidden,
      width: 120,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) =>
        formatRequirement((params.value as string | null) ?? null),
    }),
  },
  {
    key: "ccrn_status",
    label: "CCRN",
    isMeaningful: (item) => item.ccrn_status !== null,
    build: (pref) => ({
      colId: "ccrn_status",
      field: "ccrn_status",
      headerName: "CCRN",
      hide: pref.hidden,
      width: 120,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) =>
        formatRequirement((params.value as string | null) ?? null),
    }),
  },
];
