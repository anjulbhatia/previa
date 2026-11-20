import Link from "next/link";

import { CaseTable } from "@/components/case-table";
import { Card, SectionHeading, StatCard } from "@/components/ui";
import { getCases } from "@/lib/api";

export const dynamic = "force-dynamic";

const STATUSES = ["all", "open", "in_review", "scheduled", "closed"];

export default async function PractitionerCasesPage({
  searchParams,
}: {
  searchParams: Promise<{ status?: string; priority?: string }>;
}) {
  const params = await searchParams;
  const status = params.status ?? "all";
  const priority = params.priority ?? "all";

  const allCases = await getCases();
  let cases = allCases;
  if (status !== "all") cases = cases.filter((item) => item.status === status);
  if (priority !== "all") cases = cases.filter((item) => item.priority === priority);

  const high = allCases.filter((item) => item.priority === "high").length;
  const open = allCases.filter((item) => item.status === "open" || item.status === "in_review").length;

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <SectionHeading
        eyebrow="Practitioner · cases"
        title="Every tracked case"
        description="Cases are operational records on synthetic people. Priority comes from the rule engine; status reflects human workflow."
      />

      <div className="grid gap-4 sm:grid-cols-3">
        <StatCard label="All cases" value={allCases.length} />
        <StatCard label="High priority" value={high} tone="rose" />
        <StatCard label="Open / in review" value={open} tone="teal" />
      </div>

      <Card className="mt-6">
        <div className="flex flex-col gap-3 border-b border-slate-100 pb-4 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex flex-wrap items-center gap-1.5">
            <span className="mr-1 text-xs font-semibold uppercase tracking-wide text-slate-500">Status</span>
            {STATUSES.map((value) => (
              <Link
                key={value}
                href={`/p/cases?status=${value}${priority !== "all" ? `&priority=${priority}` : ""}`}
                className={
                  value === status
                    ? "rounded-full bg-teal-700 px-3 py-1 text-xs font-semibold text-white"
                    : "rounded-full border border-slate-200 bg-white px-3 py-1 text-xs font-medium text-slate-600 hover:bg-slate-50"
                }
              >
                {value.replace("_", " ")}
              </Link>
            ))}
          </div>
          <div className="flex flex-wrap items-center gap-1.5">
            <span className="mr-1 text-xs font-semibold uppercase tracking-wide text-slate-500">Priority</span>
            {["all", "high", "moderate", "low"].map((value) => (
              <Link
                key={value}
                href={`/p/cases?priority=${value}${status !== "all" ? `&status=${status}` : ""}`}
                className={
                  value === priority
                    ? "rounded-full bg-slate-900 px-3 py-1 text-xs font-semibold text-white"
                    : "rounded-full border border-slate-200 bg-white px-3 py-1 text-xs font-medium text-slate-600 hover:bg-slate-50"
                }
              >
                {value}
              </Link>
            ))}
          </div>
        </div>
        <div className="mt-4">
          <CaseTable cases={cases} />
        </div>
      </Card>
    </div>
  );
}
