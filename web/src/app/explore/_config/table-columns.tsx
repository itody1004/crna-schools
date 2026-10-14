import { APPLICATION_COLUMN_DESCRIPTORS } from "./columns/application";
import { BASICS_COLUMN_DESCRIPTORS } from "./columns/basics";
import { ELIGIBILITY_COLUMN_DESCRIPTORS } from "./columns/eligibility";
import { STATUS_COLUMN_DESCRIPTORS } from "./columns/status";
import {
  buildInitialPreferences,
  isColumnMeaningful,
  type ColumnDescriptor,
  type ColumnGroupMeta,
  type ColumnKey,
  type ColumnPreference,
  type PinDirection,
} from "./columns/types";
import { GROUP_LAYOUT, groupMetaForColumnKey } from "./grouping";
import { buildPrerequisiteSubjectDescriptors, prerequisiteSubjectLabel, subjectColumnKey, subjectFilterOptions } from "./prerequisites";
import { GRID_THEME } from "./theme";
import type { ExplorerDatasetItem } from "@/shared/api";

export {
  buildInitialPreferences,
  GRID_THEME,
  GROUP_LAYOUT,
  groupMetaForColumnKey,
  isColumnMeaningful,
  prerequisiteSubjectLabel,
  subjectColumnKey,
  subjectFilterOptions,
  type ColumnDescriptor,
  type ColumnGroupMeta,
  type ColumnKey,
  type ColumnPreference,
  type PinDirection,
};

export function buildColumnDescriptors(allItems: ExplorerDatasetItem[]): ColumnDescriptor[] {
  return [
    ...BASICS_COLUMN_DESCRIPTORS,
    ...APPLICATION_COLUMN_DESCRIPTORS,
    ...ELIGIBILITY_COLUMN_DESCRIPTORS,
    ...STATUS_COLUMN_DESCRIPTORS,
    ...buildPrerequisiteSubjectDescriptors(allItems),
  ];
}
