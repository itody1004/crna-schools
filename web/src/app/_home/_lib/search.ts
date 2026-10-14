import { DEGREE_OPTIONS, GRE_OPTIONS, SORT_OPTIONS, STATE_OPTIONS } from "./options";

export type HomeSimpleFilterValues = {
  q: string;
  state: string;
  degree: string;
  gre: string;
  sort: string;
};

export type FilterOption = {
  value: string;
  label: string;
};

export const DEFAULT_HOME_SIMPLE_FILTERS: HomeSimpleFilterValues = {
  q: "",
  state: "",
  degree: "",
  gre: "",
  sort: "name",
};

export { DEGREE_OPTIONS, GRE_OPTIONS, SORT_OPTIONS, STATE_OPTIONS };

function setIf(params: URLSearchParams, key: string, value: string): void {
  if (value.trim()) {
    params.set(key, value.trim());
  }
}

export function buildHomeFilterQuery(filters: HomeSimpleFilterValues): URLSearchParams {
  const query = new URLSearchParams();
  setIf(query, "q", filters.q);
  setIf(query, "state", filters.state);
  setIf(query, "degree", filters.degree);
  setIf(query, "gre", filters.gre);
  if (filters.sort !== DEFAULT_HOME_SIMPLE_FILTERS.sort) {
    query.set("sort", filters.sort);
  }
  return query;
}
