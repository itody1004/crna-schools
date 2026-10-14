export type FilterOption = {
  value: string;
  label: string;
};

export const SORT_OPTIONS: FilterOption[] = [
  { value: "name", label: "Best match" },
  { value: "cost", label: "Lowest cost" },
  { value: "deadline", label: "Earliest deadline" },
  { value: "updated", label: "Recently updated" },
];

export const DEGREE_OPTIONS: FilterOption[] = [
  { value: "", label: "All degrees" },
  { value: "DNP", label: "DNP" },
  { value: "DNAP", label: "DNAP" },
  { value: "DNP_NA", label: "DNP-NA" },
  { value: "OTHER", label: "Other" },
];

export const GRE_OPTIONS: FilterOption[] = [
  { value: "", label: "All GRE policies" },
  { value: "required_or_conditional", label: "Required or conditional" },
  { value: "preferred", label: "Preferred" },
  { value: "not_required", label: "Not required" },
  { value: "unknown", label: "Unknown" },
];

const STATE_PAIRS = [
  ["AL", "Alabama"],
  ["AK", "Alaska"],
  ["AZ", "Arizona"],
  ["AR", "Arkansas"],
  ["CA", "California"],
  ["CO", "Colorado"],
  ["CT", "Connecticut"],
  ["DE", "Delaware"],
  ["DC", "District of Columbia"],
  ["FL", "Florida"],
  ["GA", "Georgia"],
  ["HI", "Hawaii"],
  ["ID", "Idaho"],
  ["IL", "Illinois"],
  ["IN", "Indiana"],
  ["IA", "Iowa"],
  ["KS", "Kansas"],
  ["KY", "Kentucky"],
  ["LA", "Louisiana"],
  ["ME", "Maine"],
  ["MD", "Maryland"],
  ["MA", "Massachusetts"],
  ["MI", "Michigan"],
  ["MN", "Minnesota"],
  ["MS", "Mississippi"],
  ["MO", "Missouri"],
  ["MT", "Montana"],
  ["NE", "Nebraska"],
  ["NV", "Nevada"],
  ["NH", "New Hampshire"],
  ["NJ", "New Jersey"],
  ["NM", "New Mexico"],
  ["NY", "New York"],
  ["NC", "North Carolina"],
  ["ND", "North Dakota"],
  ["OH", "Ohio"],
  ["OK", "Oklahoma"],
  ["OR", "Oregon"],
  ["PA", "Pennsylvania"],
  ["RI", "Rhode Island"],
  ["SC", "South Carolina"],
  ["SD", "South Dakota"],
  ["TN", "Tennessee"],
  ["TX", "Texas"],
  ["UT", "Utah"],
  ["VT", "Vermont"],
  ["VA", "Virginia"],
  ["WA", "Washington"],
  ["WV", "West Virginia"],
  ["WI", "Wisconsin"],
  ["WY", "Wyoming"],
] as const;

export const STATE_OPTIONS: FilterOption[] = [
  { value: "", label: "All states" },
  ...STATE_PAIRS.map(([value, label]) => ({ value, label })),
];
