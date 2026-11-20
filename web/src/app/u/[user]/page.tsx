import Link from "next/link";

import { CaseTable } from "@/components/case-table";
import { BarList, Card, Disclaimer, SectionHeading, StatCard } from "@/components/ui";
import { UserNav } from "@/components/user-nav";
import { getWorkspace } from "@/lib/api";

export const dynamic = "force-dynamic";

export default async function UserWorkspacePage({ params }: { params: Promise<{ user: string }> }) {
  const { user: slug } = await params;
  const { user, cases, stats } = await getWorkspace(slug);

  const statusCounts: Record<string, number> = {};
  for (const item of cases) {
    const label = item.status.replace("_", " ");
    statusCounts[label] = (statusCounts[label] ?? 0) + 1;
  }

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <div className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.18em] text-teal-700">User workspace</p>
          <h1 className="mt-1 text-3xl font-semibold tracking-tight text-slate-950">{user.name}</h1>
          <p className="mt-1 text-sm text-slate-600">
            {user.email} · <span className="capitalize">{user.role}</span>
          </p>
        </div>
        <UserNav user={slug} />
      </div>

      <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard label="Assigned cases" value={stats.total} hint="Synthetic people assigned to this workspace" tone="teal" />
        <StatCard label="High priority" value={stats.high} hint="Rule-engine band high" tone="rose" />
        <StatCard label="Open / in review" value={stats.open} hint="Needs follow-up" tone="amber" />
        <StatCard label="Notes" value={stats.notes} hint="Operational notes in SQLite" />
      </div>

      <div className="mt-8 grid gap-6 lg:grid-cols-[1.35fr_0.65fr]">
        <Card>
          <SectionHeading eyebrow="Assigned work" title="Cases in this workspace" action={<Link href={`/u/${encodeURIComponent(slug)}/cases`} className="text-sm font-semibold text-teal-700">All cases</Link>} />
          <CaseTable cases={cases} showOwner={false} />
        </Card>
        <div className="space-y-6">
          <Card>
            <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">Case status</h2>
            <div className="mt-4">
              <BarList
                data={statusCounts}
                colors={{
                  open: "bg-sky-500",
                  "in review": "bg-violet-500",
                  scheduled: "bg-teal-600",
                  closed: "bg-slate-400",
                }}
              />
            </div>
          </Card>
          <Card>
            <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">Workspace shortcuts</h2>
            <div className="mt-3 space-y-2 text-sm">
              <Link href={`/u/${encodeURIComponent(slug)}/evaluation`} className="block rounded-xl border border-slate-200 px-3 py-2.5 font-medium text-slate-700 hover:border-teal-300 hover:bg-teal-50">
                Evaluation & calibration →
              </Link>
              <Link href={`/u/${encodeURIComponent(slug)}/history`} className="block rounded-xl border border-slate-200 px-3 py-2.5 font-medium text-slate-700 hover:border-teal-300 hover:bg-teal-50">
                Activity history →
              </Link>
              <Link href="/admin" className="block rounded-xl border border-slate-200 px-3 py-2.5 font-medium text-slate-700 hover:border-teal-300 hover:bg-teal-50">
                Admin console →
              </Link>
            </div>
          </Card>
          <Disclaimer>
            This workspace is a synthetic prototype. No message is sent and no
            appointment is booked automatically.
          </Disclaimer>
        </div>
      </div>
    </div>
  );
}
