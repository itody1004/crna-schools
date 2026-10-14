import type { ReactNode } from "react";

import { formatUrlLabel, type Metric } from "../_lib/format";
import styles from "../page.module.css";

export function renderContactValue(label: string, value: string): ReactNode {
  if (value === "n/a") {
    return <strong className={styles.emptyValue}>{value}</strong>;
  }
  if (label === "Website") {
    return (
      <strong>
        <a className={styles.inlineLink} href={value} rel="noreferrer" target="_blank">
          {formatUrlLabel(value)}
        </a>
      </strong>
    );
  }
  if (label === "Email") {
    return (
      <strong>
        <a className={styles.inlineLink} href={`mailto:${value}`}>
          {value}
        </a>
      </strong>
    );
  }
  if (label === "Phone") {
    return (
      <strong>
        <a className={styles.inlineLink} href={`tel:${value.replace(/[^\d+]/g, "")}`}>
          {value}
        </a>
      </strong>
    );
  }
  return <strong>{value}</strong>;
}

export function MetricGrid({ items, className }: { items: Metric[]; className?: string }) {
  return (
    <div className={[styles.metricGrid, className].filter(Boolean).join(" ")}>
      {items.map((item) => (
        <div className={styles.metricCard} key={item.label}>
          <span>{item.label}</span>
          <strong className={item.value === "n/a" ? styles.emptyValue : undefined}>{item.value}</strong>
        </div>
      ))}
    </div>
  );
}

export function MetricSection({
  kicker,
  title,
  items,
  note,
}: {
  kicker: string;
  title: string;
  items: Metric[];
  note?: string | null;
}) {
  return (
    <section className={styles.sectionPanel}>
      <div className={styles.sectionHeader}>
        <p className="kicker">{kicker}</p>
        <h3>{title}</h3>
      </div>
      <MetricGrid items={items} />
      {note ? <p className={styles.sectionNote}>{note}</p> : null}
    </section>
  );
}

export function KeyValueList({
  items,
  className,
}: {
  items: Metric[];
  className?: string;
}) {
  return (
    <dl className={[styles.keyValueList, className].filter(Boolean).join(" ")}>
      {items.map((item) => (
        <div className={styles.keyValueItem} key={item.label}>
          <dt>{item.label}</dt>
          <dd className={item.value === "n/a" ? styles.emptyValue : undefined}>{item.value}</dd>
        </div>
      ))}
    </dl>
  );
}
