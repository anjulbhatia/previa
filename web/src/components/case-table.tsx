import Link from "next/link";

import type { CaseRecord } from "@/lib/types";
import { RiskBadge, StatusBadge } from "./ui";

export function CaseTable({
  cases,
  showOwner = true,
}: {
  cases: CaseRecord[];
  showOwner?: boolean;
}) {
  if (cases.length === 0) {
    return (
      <div className="rounded-2xl border border-dashed border-slate-300 bg-white/60 p-8 text-center text-sm text-slate-500">
        No cases yet. Create one from the admin console or the case explorer.
      </div>
    );
  }
  return (
    <div className="overflow-hidden rounded-2xl border border-slate-200 bg-white">
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-slate-200 text-sm">
          <thead className="bg-slate-50 text-left text-xs font-semibold uppercase tracking-wide text-slate-500">
            <tr>
              <th className="px-4 py-3">Case</th>
              <th className="px-4 py-3">Person</th>
              <th className="px-4 py-3">Priority</th>
              <th className="px-4 py-3">Status</th>
              {showOwner ? <th className="px-4 py-3">Owner</th> : null}
              <th className="px-4 py-3">Updated</th>
              <th className="px-4 py-3 text-right">Open</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {cases.map((item) => (
              <tr key={item.id} className="transition hover:bg-slate-50/80">
                <td className="max-w-[260px] px-4 py-3">
                  <p className="truncate font-medium text-slate-950">{item.title}</p>
                  <p className="truncate text-xs text-slate-500">{item.pathway ?? "Pathway pending"}</p>
                </td>
                <td className="whitespace-nowrap px-4 py-3 font-mono text-xs text-slate-600">{item.person_id}</td>
                <td className="px-4 py-3"><RiskBadge band={item.priority} /></td>
                <td className="px-4 py-3"><StatusBadge status={item.status} /></td>
                {showOwner ? (
                  <td className="whitespace-nowrap px-4 py-3 text-slate-600">{item.owner_name ?? "Unassigned"}</td>
                ) : null}
                <td className="whitespace-nowrap px-4 py-3 text-xs text-slate-500">{item.updated_at.slice(0, 10)}</td>
                <td className="px-4 py-3 text-right">
                  <Link
                    href={`/t/${item.id}`}
                    className="rounded-lg border border-slate-200 px-2.5 py-1 text-xs font-semibold text-slate-700 hover:border-teal-300 hover:bg-teal-50 hover:text-teal-800"
                  >
                    View
                  </Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
