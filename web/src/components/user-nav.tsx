import Link from "next/link";

export function UserNav({ user }: { user: string }) {
  const base = `/u/${encodeURIComponent(user)}`;
  return (
    <div className="flex flex-wrap gap-1.5 rounded-xl border border-slate-200 bg-white p-1.5">
      <Link href={base} className="rounded-lg px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-slate-50">
        Overview
      </Link>
      <Link href={`${base}/cases`} className="rounded-lg px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-slate-50">
        Cases
      </Link>
      <Link href={`${base}/history`} className="rounded-lg px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-slate-50">
        History
      </Link>
      <Link href={`${base}/evaluation`} className="rounded-lg bg-teal-700 px-3 py-1.5 text-sm font-medium text-white hover:bg-teal-800">
        Evaluation
      </Link>
    </div>
  );
}
