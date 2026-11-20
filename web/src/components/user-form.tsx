"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

const API = process.env.NEXT_PUBLIC_PREVIA_API_URL ?? "http://127.0.0.1:8000";

export function UserForm() {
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
      const response = await fetch(`${API}/users`, {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({
          name: String(data.get("name") ?? ""),
          email: String(data.get("email") ?? ""),
          role: String(data.get("role") ?? "viewer"),
        }),
      });
      if (!response.ok) throw new Error(`API returned ${response.status}. Start FastAPI to write users.`);
      form.reset();
      setMessage("User created.");
      router.refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not create user.");
    } finally {
      setPending(false);
    }
  }

  return (
    <form onSubmit={onSubmit} className="space-y-3">
      <label className="block text-sm">
        <span className="mb-1 block font-medium text-slate-700">Name</span>
        <input name="name" required className="w-full rounded-xl border border-slate-300 px-3 py-2 outline-none focus:border-teal-500" />
      </label>
      <label className="block text-sm">
        <span className="mb-1 block font-medium text-slate-700">Email</span>
        <input name="email" type="email" required className="w-full rounded-xl border border-slate-300 px-3 py-2 outline-none focus:border-teal-500" />
      </label>
      <label className="block text-sm">
        <span className="mb-1 block font-medium text-slate-700">Role</span>
        <select name="role" className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2 outline-none focus:border-teal-500">
          <option value="viewer">Viewer</option>
          <option value="practitioner">Practitioner</option>
          <option value="admin">Admin</option>
        </select>
      </label>
      {message ? <p className="rounded-lg bg-teal-50 px-3 py-2 text-sm text-teal-800">{message}</p> : null}
      {error ? <p className="rounded-lg bg-rose-50 px-3 py-2 text-sm text-rose-800">{error}</p> : null}
      <button type="submit" disabled={pending} className="rounded-xl bg-teal-700 px-4 py-2 text-sm font-semibold text-white hover:bg-teal-800 disabled:opacity-60">
        {pending ? "Creating..." : "Create user"}
      </button>
    </form>
  );
}
