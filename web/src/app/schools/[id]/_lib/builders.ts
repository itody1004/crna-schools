import type { SchoolProgram, Metric } from "./format";
import { formatText } from "./format";

export function buildContactItems(program: SchoolProgram): Array<Metric> {
  const base: Array<Metric> = [
    { label: "Program administrator", value: formatText(program.program_administrator_raw) },
    { label: "Email", value: formatText(program.detail_email) },
    { label: "Phone", value: formatText(program.detail_phone_raw) },
    { label: "Website", value: formatText(program.detail_website_url ?? program.web_url) },
    { label: "Address", value: formatText(program.detail_address_raw) },
  ];
  const extras = Object.entries(program.contacts_raw ?? {})
    .filter(([label]) => !["Program Administrator", "Website", "Email", "Phone", "Address"].includes(label))
    .map(([label, value]) => ({ label, value: formatText(value) }));
  return [...base, ...extras].filter((item) => item.value !== "n/a");
}

export function buildProgramLinks(program: SchoolProgram): Array<{ label: string; href: string }> {
  const items = [
    { label: "Program site", href: program.detail_website_url ?? program.web_url ?? "" },
    { label: "Decision PDF", href: program.decision_pdf_url ?? "" },
  ];
  return items.filter((item): item is { label: string; href: string } => Boolean(item.href));
}
