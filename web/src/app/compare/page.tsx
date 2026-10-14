import Link from "next/link";

import { fetchCompare, type CompareResponse } from "@/shared/api";

type QueryValue = string | string[] | undefined;
type SearchParams = Record<string, QueryValue>;

function toArray(value: QueryValue): string[] {
  if (!value) {
    return [];
  }
  if (Array.isArray(value)) {
    return value;
  }
  return [value];
}

function parseSchoolIds(value: QueryValue): string[] {
  const parts = toArray(value)
    .flatMap((entry) => entry.split(","))
    .map((entry) => entry.trim())
    .filter(Boolean);
  return Array.from(new Set(parts)).slice(0, 8);
}

function formatCell(value: string | number | null | undefined): string {
  if (value === null || value === undefined || value === "") {
    return "-";
  }
  return String(value);
}

export default async function ComparePage({
  searchParams,
}: {
  searchParams: Promise<SearchParams>;
}) {
  const resolved = await searchParams;
  const ids = parseSchoolIds(resolved.ids);

  let data: CompareResponse | null = null;
  let error: string | null = null;

  if (ids.length >= 2) {
    try {
      data = await fetchCompare(ids);
    } catch (err) {
      error = err instanceof Error ? err.message : "Failed to compare schools";
    }
  }

  return (
    <section className="section-spacer">
      <div className="panel section-spacer">
        <p className="kicker">Compare</p>
        <h1 className="title">School comparison board</h1>
        <p className="subtitle">Use 2 to 8 catalog IDs. Query params from the school list work here directly.</p>
        <form action="/compare" className="toolbar" method="get">
          <input defaultValue={ids.join(",")} name="ids" placeholder="id1,id2,id3" />
          <button type="submit">Load comparison</button>
        </form>
        <p className="muted">Selected: {ids.length}</p>
        <Link className="linkish" href="/">
          Back to schools
        </Link>
      </div>

      {ids.length > 0 && ids.length < 2 ? (
        <div className="empty-banner">Select at least 2 schools.</div>
      ) : null}
      {error ? <div className="error-banner">API error: {error}</div> : null}

      {data ? (
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                {data.columns.map((column) => (
                  <th key={column}>{column}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {data.rows.map((row, index) => (
                <tr key={`row-${index}`}>
                  {data.columns.map((column) => (
                    <td key={`${index}-${column}`}>{formatCell(row[column])}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : null}
    </section>
  );
}
