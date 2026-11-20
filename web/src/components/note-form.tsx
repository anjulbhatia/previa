"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

const API = process.env.NEXT_PUBLIC_PREVIA_API_URL ?? "http://127.0.0.1:8000";

export function NoteForm() {
  const router = useRouter();
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [pending, setPending] = useState(false);

  async function onSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    setPending(true);
    setMessage(null);
    setError(null);
    try {
      const response = await fetch(`${API}/cases/${data.get("case_id")}/notes`, {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({
          author: String(data.get("author") ?? "Reviewer"),
          body: String(data.get("body") ?? ""),
        }),
      });
      if (!response.ok) throw new Error(`API returned ${response.status}. Start FastAPI to write notes.`);
      setMessage("Note added.");
      router.refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not add note.");
    } finally {
      setPending(false);
    }
  }

  return (
    <form onSubmit={onSubmit} className="space-y-3">
      <div className="grid gap-3 sm:grid-cols-2">
        <label className="block text-sm">
          <span className="mb-1 block font-medium text-slate-700">Case id</span>
          <input name="case_id" type="number" min={1} defaultValue={1} required className="w-full rounded-xl border border-slate-300 px-3 py-2 outline-none focus:border-teal-500" />
        </label>
        <label className="block text-sm">
          <span className="mb-1 block font-medium text-slate-700">Author</span>
          <input name="author" defaultValue="Reviewer" required className="w-full rounded-xl border border-slate-300 px-3 py-2 outline-none focus:border-teal-500" />
        </label>
      </div>
      <label className="block text-sm">
        <span className="mb-1 block font-medium text-slate-700">Note</span>
        <textarea name="body" rows={3} required className="w-full rounded-xl border border-slate-300 px-3 py-2 outline-none focus:border-teal-500" />
      </label>
      {message ? <p className="rounded-lg bg-teal-50 px-3 py-2 text-sm text-teal-800">{message}</p> : null}
      {error ? <p className="rounded-lg bg-rose-50 px-3 py-2 text-sm text-rose-800">{error}</p> : null}
      <button type="submit" disabled={pending} className="rounded-xl bg-slate-900 px-4 py-2 text-sm font-semibold text-white hover:bg-slate-800 disabled:opacity-60">
        {pending ? "Adding..." : "Add note"}
      </button>
    </form>
  );
}
