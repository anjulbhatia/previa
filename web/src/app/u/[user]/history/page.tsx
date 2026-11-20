import { Card, SectionHeading, StatusBadge } from "@/components/ui";
import { UserNav } from "@/components/user-nav";
import { getWorkspace } from "@/lib/api";
import { demoHistory } from "@/lib/demo-data";

export const dynamic = "force-dynamic";

export default async function UserHistoryPage({ params }: { params: Promise<{ user: string }> }) {
  const { user: slug } = await params;
  const { user, cases } = await getWorkspace(slug);

  const events = [
    ...demoHistory,
    ...cases.map((item, index) => ({
      id: 100 + index,
      at: item.updated_at.slice(0, 16).replace("T", " "),
      actor: item.owner_name ?? "System",
      action: `Case ${item.status.replace("_", " ")}`,
      detail: `${item.title} · ${item.person_id}`,
    })),
  ].slice(0, 12);

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <div className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
        <SectionHeading
          eyebrow={`${user.name} · history`}
          title="Activity history"
          description="A synthetic audit trail of case creation, notes, recall actions and message drafts. Nothing was sent automatically."
        />
        <UserNav user={slug} />
      </div>

      <div className="grid gap-6 lg:grid-cols-[1.2fr_0.8fr]">
        <Card>
          <ol className="relative space-y-5 border-l border-slate-200 pl-5">
            {events.map((event) => (
              <li key={event.id} className="relative">
                <span className="absolute -left-[26px] top-1.5 h-3 w-3 rounded-full border-2 border-white bg-teal-600" />
                <p className="text-xs font-medium text-slate-500">{event.at}</p>
                <p className="mt-0.5 font-semibold text-slate-950">{event.action}</p>
                <p className="mt-0.5 text-sm leading-6 text-slate-600">{event.detail}</p>
                <p className="mt-1 text-xs text-slate-500">by {event.actor}</p>
              </li>
            ))}
          </ol>
        </Card>
        <Card>
          <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">Cases in scope</h2>
          <ul className="mt-3 divide-y divide-slate-100">
            {cases.map((item) => (
              <li key={item.id} className="py-3">
                <div className="flex items-center justify-between gap-3">
                  <p className="text-sm font-medium text-slate-900">{item.title}</p>
                  <StatusBadge status={item.status} />
                </div>
                <p className="mt-1 font-mono text-xs text-slate-500">{item.person_id} · updated {item.updated_at.slice(0, 10)}</p>
              </li>
            ))}
          </ul>
        </Card>
      </div>
    </div>
  );
}
