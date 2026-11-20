import Link from "next/link";

import { CaseForm } from "@/components/case-form";
import { CaseTable } from "@/components/case-table";
import { NoteForm } from "@/components/note-form";
import { UserForm } from "@/components/user-form";
import { Card, Disclaimer, SectionHeading, StatCard, StatusBadge } from "@/components/ui";
import { getCases, getUsers } from "@/lib/api";

export const dynamic = "force-dynamic";

export default async function AdminPage() {
  const [cases, users] = await Promise.all([getCases(), getUsers()]);
  const notes = cases.reduce((sum, item) => sum + (item.note_count ?? 0), 0);
  const high = cases.filter((item) => item.priority === "high").length;

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <SectionHeading
        eyebrow="Admin console"
        title="Operational store"
        description="Create and review cases, notes and users in the shared SQLite store. The FastAPI service must be running for writes; reads fall back to the demo snapshot."
      />

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard label="Cases" value={cases.length} tone="teal" />
        <StatCard label="High priority" value={high} tone="rose" />
        <StatCard label="Notes" value={notes} />
        <StatCard label="Users" value={users.length} />
      </div>

      <div className="mt-8 grid gap-6 lg:grid-cols-[1.35fr_0.65fr]">
        <Card>
          <SectionHeading eyebrow="Cases" title="All tracked cases" action={<Link href="/p/cases" className="text-sm font-semibold text-teal-700">Filters</Link>} />
          <CaseTable cases={cases} />
        </Card>

        <div className="space-y-6">
          <Card>
            <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">Create case</h2>
            <div className="mt-4">
              <CaseForm />
            </div>
          </Card>
          <Card>
            <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">Add note</h2>
            <div className="mt-4">
              <NoteForm />
            </div>
          </Card>
          <Card>
            <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">Create user</h2>
            <div className="mt-4">
              <UserForm />
            </div>
          </Card>
        </div>
      </div>

      <div className="mt-8 grid gap-6 lg:grid-cols-2">
        <Card>
          <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">Users</h2>
          <div className="mt-3 overflow-x-auto">
            <table className="min-w-full divide-y divide-slate-200 text-sm">
              <thead className="text-left text-xs uppercase tracking-wide text-slate-500">
                <tr>
                  <th className="py-2 pr-4">Name</th>
                  <th className="px-3 py-2">Email</th>
                  <th className="px-3 py-2">Role</th>
                  <th className="px-3 py-2 text-right">Workspace</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {users.map((user) => (
                  <tr key={user.id}>
                    <td className="py-2.5 pr-4 font-medium text-slate-900">{user.name}</td>
                    <td className="px-3 py-2.5 text-xs text-slate-600">{user.email}</td>
                    <td className="px-3 py-2.5">
                      <span className="rounded-full border border-slate-200 bg-slate-50 px-2 py-0.5 text-xs capitalize text-slate-600">{user.role}</span>
                    </td>
                    <td className="px-3 py-2.5 text-right">
                      <Link
                        href={`/u/${encodeURIComponent(user.name.replace(/\s+/g, "-"))}`}
                        className="text-xs font-semibold text-teal-700 hover:text-teal-900"
                      >
                        Open
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
        <div className="space-y-4">
          <Disclaimer>
            Writes require the FastAPI service and the shared SQLite file. The
            Drizzle schema in <code className="rounded bg-amber-100 px-1">web/src/db</code> mirrors
            the Python schema.
          </Disclaimer>
          <Card>
            <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">Commands</h2>
            <pre className="mt-3 overflow-x-auto rounded-xl bg-slate-950 p-4 text-xs leading-6 text-slate-200">
{`uvicorn api:app --reload
streamlit run dashboard/app.py
python -m evals.ml_evals
python mcp/previa_mcp.py`}
            </pre>
            <p className="mt-3 text-xs leading-5 text-slate-500">
              API docs are available at <a className="text-teal-700" href="http://127.0.0.1:8000/docs">127.0.0.1:8000/docs</a>.
            </p>
          </Card>
          <Card>
            <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">Case status totals</h2>
            <div className="mt-3 flex flex-wrap gap-2">
              {Array.from(new Set(cases.map((item) => item.status))).map((status) => (
                <span key={status} className="flex items-center gap-2 rounded-full border border-slate-200 px-3 py-1 text-xs text-slate-600">
                  <StatusBadge status={status} />
                  {cases.filter((item) => item.status === status).length}
                </span>
              ))}
            </div>
          </Card>
        </div>
      </div>
    </div>
  );
}
