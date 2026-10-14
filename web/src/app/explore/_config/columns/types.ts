import type { ColDef } from "ag-grid-community";

import type { ExplorerDatasetItem } from "@/shared/api";

export type ColumnKey = string;

export type PinDirection = "left" | "right" | null;

export type ColumnPreference = {
  hidden: boolean;
  pinned: PinDirection;
};

export type ColumnGroupMeta = {
  section: string;
  subgroup: string;
};

export type ColumnDescriptor = {
  key: ColumnKey;
  label: string;
  defaultPinned?: PinDirection;
  isMeaningful?: (item: ExplorerDatasetItem) => boolean;
  build: (pref: ColumnPreference) => ColDef<ExplorerDatasetItem>;
};

export function buildInitialPreferences(descriptors: ColumnDescriptor[]): Record<ColumnKey, ColumnPreference> {
  return Object.fromEntries(
    descriptors.map((descriptor) => [
      descriptor.key,
      {
        hidden: false,
        pinned: descriptor.defaultPinned ?? null,
      },
    ]),
  ) as Record<ColumnKey, ColumnPreference>;
}

export function isColumnMeaningful(
  key: ColumnKey,
  items: ExplorerDatasetItem[],
  descriptors: ColumnDescriptor[],
): boolean {
  const descriptor = descriptors.find((item) => item.key === key);
  if (!descriptor?.isMeaningful) {
    return true;
  }
  return items.some((item) => descriptor.isMeaningful?.(item));
}
