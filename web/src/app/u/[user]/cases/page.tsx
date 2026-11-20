import { CaseTable } from "@/components/case-table";
import { Card, SectionHeading, StatCard } from "@/components/ui";
import { UserNav } from "@/components/user-nav";
import { getWorkspace } from "@/lib/api";

export const dynamic = "force-dynamic";

export default async function UserCasesPage({ params }: { params: Promise<{ user: string }> }) {
  const { user: slug } = await params;
  const { user, cases, stats } = await getWorkspace(slug);

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <div className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
        <SectionHeading
          eyebrow={`${user.name} · cases`}
          title="Assigned and reviewed cases"
          description="Operational case records linked to synthetic people. Use the case page for the full explanation, pathway and message."
        />
        <UserNav user={slug} />
      </div>

      <div className="grid gap-4 sm:grid-cols-3">
        <StatCard label="Cases" value={stats.total} />
        <StatCard label="High priority" value={stats.high} tone="rose" />
        <StatCard label="Open / in review" value={stats.open} tone="teal" />
      </div>

      <Card className="mt-6">
        <CaseTable cases={cases} showOwner={false} />
      </Card>
    </div>
  );
}
