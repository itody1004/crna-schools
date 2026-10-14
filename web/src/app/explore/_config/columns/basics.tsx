import Link from "next/link";
import type { ICellRendererParams, ValueFormatterParams } from "ag-grid-community";

import type { ExplorerDatasetItem } from "@/shared/api";

import { formatLifecycle, formatNumberValue } from "../../_lib/display";
import type { ColumnDescriptor } from "./types";
import styles from "../../page.module.css";

export const BASICS_COLUMN_DESCRIPTORS: ColumnDescriptor[] = [
  {
    key: "school_name",
    label: "School",
    isMeaningful: (item) => Boolean(item.school_name),
    build: (pref) => ({
      colId: "school_name",
      field: "school_name",
      headerName: "School",
      hide: pref.hidden,
      minWidth: 220,
      pinned: pref.pinned ?? undefined,
      cellRenderer: (params: ICellRendererParams<ExplorerDatasetItem>) => {
        if (!params.data) {
          return null;
        }
        return (
          <Link className={styles.gridLink} href={`/schools/${params.data.id}`}>
            {String(params.value ?? "")}
          </Link>
        );
      },
    }),
  },
  {
    key: "state",
    label: "State",
    isMeaningful: (item) => Boolean(item.state),
    build: (pref) => ({
      colId: "state",
      field: "state",
      headerName: "State",
      hide: pref.hidden,
      width: 110,
      pinned: pref.pinned ?? undefined,
    }),
  },
  {
    key: "location",
    label: "City",
    isMeaningful: (item) => Boolean(item.location),
    build: (pref) => ({
      colId: "location",
      field: "location",
      headerName: "City",
      hide: pref.hidden,
      minWidth: 150,
      pinned: pref.pinned ?? undefined,
    }),
  },
  {
    key: "degree_type",
    label: "Degree",
    isMeaningful: (item) => Boolean(item.degree_type),
    build: (pref) => ({
      colId: "degree_type",
      field: "degree_type",
      headerName: "Degree",
      hide: pref.hidden,
      width: 120,
      pinned: pref.pinned ?? undefined,
    }),
  },
  {
    key: "crna_lifecycle_status",
    label: "Lifecycle",
    isMeaningful: (item) => Boolean(item.crna_lifecycle_status),
    build: (pref) => ({
      colId: "crna_lifecycle_status",
      field: "crna_lifecycle_status",
      headerName: "Lifecycle",
      hide: pref.hidden,
      minWidth: 140,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) =>
        formatLifecycle((params.value as ExplorerDatasetItem["crna_lifecycle_status"]) ?? "active"),
    }),
  },
  {
    key: "credit_hours",
    label: "Credits",
    isMeaningful: (item) => item.credit_hours !== null,
    build: (pref) => ({
      colId: "credit_hours",
      field: "credit_hours",
      headerName: "Credits",
      hide: pref.hidden,
      width: 110,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) =>
        formatNumberValue((params.value as number | null) ?? null),
    }),
  },
  {
    key: "duration_months",
    label: "Duration",
    isMeaningful: (item) => item.duration_months !== null,
    build: (pref) => ({
      colId: "duration_months",
      field: "duration_months",
      headerName: "Duration",
      hide: pref.hidden,
      width: 120,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) =>
        formatNumberValue((params.value as number | null) ?? null),
    }),
  },
  {
    key: "starting_month",
    label: "Start month",
    isMeaningful: (item) => Boolean(item.starting_month),
    build: (pref) => ({
      colId: "starting_month",
      field: "starting_month",
      headerName: "Start month",
      hide: pref.hidden,
      minWidth: 130,
      pinned: pref.pinned ?? undefined,
      valueFormatter: (params: ValueFormatterParams<ExplorerDatasetItem>) => String(params.value ?? "n/a"),
    }),
  },
];
