import type { ValueFormatterParams } from "ag-grid-community";

import type { ExplorerDatasetItem } from "@/shared/api";

import { formatDate } from "../../_lib/display";
import type { ColumnDescriptor } from "./types";

export const STATUS_COLUMN_DESCRIPTORS: ColumnDescriptor[] = [
  {
    key: "accreditation_dlr_date",
    label: "Last review",
    isMeaningful: (item) => Boolean(item.accreditation_dlr_date),
    build: (pref) => ({
      colId: "accreditation_dlr_date",
      field: "accreditation_dlr_date",
      headerName: "Last review",
      hide: pref.hidden,
      minWidth: 150,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) => formatDate((params.value as string | null) ?? null),
    }),
  },
  {
    key: "accreditation_nrd_date",
    label: "Next review",
    isMeaningful: (item) => Boolean(item.accreditation_nrd_date),
    build: (pref) => ({
      colId: "accreditation_nrd_date",
      field: "accreditation_nrd_date",
      headerName: "Next review",
      hide: pref.hidden,
      minWidth: 150,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) => formatDate((params.value as string | null) ?? null),
    }),
  },
  {
    key: "closure_effective_date",
    label: "Closure date",
    isMeaningful: (item) => Boolean(item.closure_effective_date),
    build: (pref) => ({
      colId: "closure_effective_date",
      field: "closure_effective_date",
      headerName: "Closure date",
      hide: pref.hidden,
      minWidth: 150,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) => formatDate((params.value as string | null) ?? null),
    }),
  },
  {
    key: "accreditation_decision",
    label: "COA",
    isMeaningful: (item) => Boolean(item.accreditation_decision),
    build: (pref) => ({
      colId: "accreditation_decision",
      field: "accreditation_decision",
      headerName: "COA decision",
      hide: pref.hidden,
      minWidth: 150,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) => String(params.value ?? "n/a"),
    }),
  },
  {
    key: "last_verified_at",
    label: "Verified",
    isMeaningful: (item) => Boolean(item.last_verified_at),
    build: (pref) => ({
      colId: "last_verified_at",
      field: "last_verified_at",
      headerName: "Verified",
      hide: pref.hidden,
      minWidth: 180,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) => formatDate((params.value as string | null) ?? null),
    }),
  },
];
