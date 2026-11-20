"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

const API = process.env.NEXT_PUBLIC_PREVIA_API_URL ?? "http://127.0.0.1:8000";

export function CaseForm() {
  const router = useRouter();
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [pending, setPending] = useState(false);

  async function onSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = new FormData(form);
    setPending(true);
    setMessage(null);
    setError(null);
    try {
      const response = await fetch(`${API}/cases`, {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({
          person_id: String(data.get("person_id") ?? ""),
          title: String(data.get("title") ?? ""),
          status: String(data.get("status") ?? "open"),
          priority: String(data.get("priority") ?? "moderate"),
          pathway: String(data.get("pathway") ?? "") || null,
          summary: String(data.get("summary") ?? "") || null,
        }),
      });
      if (!response.ok) {
        throw new Error(`API returned ${response.status}. Start the FastAPI service to write.`);
      }
      const created = (await response.json()) as { id?: number };
      form.reset();
      setMessage(`Case #${created.id ?? "new"} created.`);
      router.refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not create case.");
    } finally {
      setPending(false);
    }
  }

  return (
    <form onSubmit={onSubmit} className="space-y-3">
      <div className="grid gap-3 sm:grid-cols-2">
        <label className="block text-sm">
          <span className="mb-1 block font-medium text-slate-700">Person id</span>
          <input name="person_id" defaultValue="P000001" required className="w-full rounded-xl border border-slate-300 px-3 py-2 outline-none focus:border-teal-500 focus:ring-2 focus:ring-teal-100" />
        </label>
        <label className="block text-sm">
          <span className="mb-1 block font-medium text-slate-700">Title</span>
          <input name="title" defaultValue="Manual review" required className="w-full rounded-xl border border-slate-300 px-3 py-2 outline-none focus:border-teal-500 focus:ring-2 focus:ring-teal-100" />
        </label>
        <label className="block text-sm">
          <span className="mb-1 block font-medium text-slate-700">Status</span>
          <select name="status" className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2 outline-none focus:border-teal-500">
            <option value="open">Open</option>
            <option value="in_review">In review</option>
            <option value="scheduled">Scheduled</option>
            <option value="closed">Closed</option>
          </select>
        </label>
        <label className="block text-sm">
          <span className="mb-1 block font-medium text-slate-700">Priority</span>
          <select name="priority" defaultValue="moderate" className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2 outline-none focus:border-teal-500">
            <option value="low">Low</option>
            <option value="moderate">Moderate</option>
            <option value="high">High</option>
          </select>
        </label>
      </div>
      <label className="block text-sm">
        <span className="mb-1 block font-medium text-slate-700">Pathway</span>
        <input name="pathway" placeholder="Adult comprehensive screening..." className="w-full rounded-xl border border-slate-300 px-3 py-2 outline-none focus:border-teal-500 focus:ring-2 focus:ring-teal-100" />
      </label>
      <label className="block text-sm">
        <span className="mb-1 block font-medium text-slate-700">Summary</span>
        <textarea name="summary" rows={3} className="w-full rounded-xl border border-slate-300 px-3 py-2 outline-none focus:border-teal-500 focus:ring-2 focus:ring-teal-100" />
      </label>
      {message ? <p className="rounded-lg bg-teal-50 px-3 py-2 text-sm text-teal-800">{message}</p> : null}
      {error ? <p className="rounded-lg bg-rose-50 px-3 py-2 text-sm text-rose-800">{error}</p> : null}
      <button type="submit" disabled={pending} className="rounded-xl bg-teal-700 px-4 py-2 text-sm font-semibold text-white hover:bg-teal-800 disabled:opacity-60">
        {pending ? "Creating..." : "Create case"}
      </button>
    </form>
  );
}
