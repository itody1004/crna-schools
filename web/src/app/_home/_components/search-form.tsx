"use client";

import { useRouter } from "next/navigation";
import { useState, useTransition, type FormEvent } from "react";

import {
  buildHomeFilterQuery,
  DEFAULT_HOME_SIMPLE_FILTERS,
  DEGREE_OPTIONS,
  GRE_OPTIONS,
  SORT_OPTIONS,
  STATE_OPTIONS,
  type HomeSimpleFilterValues,
} from "../_lib/search";

import styles from "@/app/page.module.css";

type Props = {
  initialFilters: HomeSimpleFilterValues;
  totalFiltered: number;
};

export default function HomeSearchForm({ initialFilters, totalFiltered }: Props) {
  const router = useRouter();
  const [filters, setFilters] = useState(initialFilters);
  const [isPending, startTransition] = useTransition();

  function updateFilter<K extends keyof HomeSimpleFilterValues>(key: K, value: HomeSimpleFilterValues[K]): void {
    setFilters((current) => ({ ...current, [key]: value }));
  }

  function pushFilters(nextFilters: HomeSimpleFilterValues): void {
    const query = buildHomeFilterQuery(nextFilters);
    const queryString = query.toString();
    const href = queryString ? `/?${queryString}` : "/";
    startTransition(() => {
      router.push(href);
    });
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>): void {
    event.preventDefault();
    pushFilters(filters);
  }

  function handleClear(): void {
    setFilters(DEFAULT_HOME_SIMPLE_FILTERS);
    startTransition(() => {
      router.push("/");
    });
  }

  return (
    <section className={styles.searchPanel}>
      <div className={styles.searchPanelHeader}>
        <div>
          <p className="kicker">Simple Search</p>
          <h2 className={styles.searchTitle}>Tighten the shortlist without leaving the map-led flow</h2>
          <p className={styles.searchLead}>
            Keep the first pass lightweight here, then switch to the advanced explorer when you need requirement-heavy filtering.
          </p>
        </div>
        <div className={styles.searchStatCard}>
          <span>Current matches</span>
          <strong>{totalFiltered}</strong>
        </div>
      </div>

      <form className={styles.searchForm} onSubmit={handleSubmit}>
        <div className={styles.queryField}>
          <label className={styles.fieldLabel} htmlFor="home-school-query">
            Search school
          </label>
          <input
            autoComplete="off"
            id="home-school-query"
            name="q"
            onChange={(event) => updateFilter("q", event.target.value)}
            placeholder="Wake Forest, UPMC, Pittsburgh..."
            value={filters.q}
          />
          <p className={styles.fieldHint}>Quick search supports school, program, city, and alias matches.</p>
        </div>

        <div className={styles.searchGrid}>
          <label className={styles.filterField}>
            <span className={styles.fieldLabel}>State</span>
            <select name="state" onChange={(event) => updateFilter("state", event.target.value)} value={filters.state}>
              {STATE_OPTIONS.map((option) => (
                <option key={option.value || "all"} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
          </label>

          <label className={styles.filterField}>
            <span className={styles.fieldLabel}>Degree</span>
            <select name="degree" onChange={(event) => updateFilter("degree", event.target.value)} value={filters.degree}>
              {DEGREE_OPTIONS.map((option) => (
                <option key={option.value || "all"} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
          </label>

          <label className={styles.filterField}>
            <span className={styles.fieldLabel}>GRE</span>
            <select name="gre" onChange={(event) => updateFilter("gre", event.target.value)} value={filters.gre}>
              {GRE_OPTIONS.map((option) => (
                <option key={option.value || "all"} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
          </label>

          <label className={styles.filterField}>
            <span className={styles.fieldLabel}>Sort</span>
            <select name="sort" onChange={(event) => updateFilter("sort", event.target.value)} value={filters.sort}>
              {SORT_OPTIONS.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
          </label>

          <div className={styles.searchActions}>
            <button disabled={isPending} type="submit">
              {isPending ? "Searching..." : "Search schools"}
            </button>
            <button className={styles.secondaryButton} onClick={handleClear} type="button">
              Clear
            </button>
          </div>
        </div>
      </form>
    </section>
  );
}
