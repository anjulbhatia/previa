import Link from "next/link";

import { CaseTable } from "@/components/case-table";
import { BarList, Card, Disclaimer, LinkButton, SectionHeading, StatCard } from "@/components/ui";
import { getCases, getSummary, getUsers } from "@/lib/api";

export default async function PractitionerPage() {
  const [summary, cases, users] = await Promise.all([getSummary(), getCases(), getUsers()]);
  const kpis = summary.kpis;
  const openCases = cases.filter((item) => item.status !== "closed");
  const highCases = cases.filter((item) => item.priority === "high");
  const practitioners = users.filter((item) => item.role === "practitioner");

  const statusCounts: Record<string, number> = {};
  for (const item of cases) {
    statusCounts[item.status.replace("_", " ")] = (statusCounts[item.status.replace("_", " ")] ?? 0) + 1;
  }
  const priorityCounts: Record<string, number> = {};
  for (const item of cases) {
    priorityCounts[item.priority] = (priorityCounts[item.priority] ?? 0) + 1;
  }

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <SectionHeading
          eyebrow="Practitioner workspace"
          title="Your caseload and population signal"
          description="A practitioner-level view of prioritised people, care gaps and engagement support. Synthetic data only."
        />
        <div className="flex flex-wrap gap-2">
          <LinkButton href="/p/cases" variant="secondary">All cases</LinkButton>
          <LinkButton href="/u/Dr-Noor">My workspace</LinkButton>
        </div>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard label="Open / in review" value={openCases.length} hint="Cases requiring action" tone="teal" />
        <StatCard label="High priority" value={highCases.length} hint="Deterministic rule-engine band" tone="rose" />
        <StatCard label="Population scored" value={summary.sampled_individuals.toLocaleString()} hint={summary.sample_note} />
        <StatCard label="Mean engagement" value={`${Math.round((kpis.mean_engagement_probability ?? 0) * 100)}%`} hint="Simulated completion probability" tone="amber" />
      </div>

      <div className="mt-8 grid gap-6 lg:grid-cols-[1.3fr_0.7fr]">
        <Card>
          <SectionHeading eyebrow="Caseload" title="Recent tracked cases" action={<Link href="/p/cases" className="text-sm font-semibold text-teal-700 hover:text-teal-900">See all</Link>} />
          <CaseTable cases={cases.slice(0, 6)} />
        </Card>

        <div className="space-y-6">
          <Card>
            <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">Case status</h2>
            <div className="mt-4">
              <BarList data={statusCounts} colors={{ open: "bg-sky-500", "in review": "bg-violet-500", scheduled: "bg-teal-600", closed: "bg-slate-400" }} />
            </div>
          </Card>
          <Card>
            <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">Case priority</h2>
            <div className="mt-4">
              <BarList data={priorityCounts} colors={{ high: "bg-rose-500", moderate: "bg-amber-500", low: "bg-teal-600" }} />
            </div>
          </Card>
          <Card>
            <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">Care gap mix</h2>
            <div className="mt-4">
              <BarList
                data={summary.care_gap_distribution}
                colors={{
                  Overdue: "bg-rose-500",
                  "Due soon": "bg-amber-500",
                  "Up to date": "bg-teal-600",
                  "Unknown (no date)": "bg-slate-400",
                }}
              />
            </div>
          </Card>
        </div>
      </div>

      <div className="mt-8 grid gap-6 lg:grid-cols-2">
        <Card>
          <SectionHeading eyebrow="Population" title="Priority distribution" description={summary.sample_note} />
          <BarList
            data={summary.risk_distribution}
            colors={{ high: "bg-rose-500", moderate: "bg-amber-500", low: "bg-teal-600" }}
          />
        </Card>
        <Card>
          <SectionHeading eyebrow="Pathways" title="Recommended pathway mix" />
          <BarList data={summary.pathway_distribution} colors={{ "Adult comprehensive screening + preventive actions": "bg-teal-600", "Well-Child Visit + growth & micronutrient focus": "bg-sky-500" }} />
        </Card>
      </div>

      <div className="mt-8 grid gap-4 md:grid-cols-2">
        <Card>
          <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">Practitioners</h2>
          <ul className="mt-3 divide-y divide-slate-100">
            {practitioners.map((user) => (
              <li key={user.id} className="flex items-center justify-between gap-3 py-2.5">
                <div>
                  <p className="text-sm font-medium text-slate-900">{user.name}</p>
                  <p className="text-xs text-slate-500">{user.email}</p>
                </div>
                <Link
                  href={`/u/${encodeURIComponent(user.name.replace(/\s+/g, "-"))}`}
                  className="rounded-lg border border-slate-200 px-2.5 py-1 text-xs font-semibold text-slate-700 hover:border-teal-300 hover:bg-teal-50"
                >
                  Workspace
                </Link>
              </li>
            ))}
          </ul>
        </Card>
        <Disclaimer>
          Engagement predictions are simulated and must not be used to decide
          whether someone deserves care. Use them only to choose outreach support.
        </Disclaimer>
      </div>
    </div>
  );
}
