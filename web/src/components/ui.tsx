import Link from "next/link";
import type { ReactNode } from "react";

export function cn(...classes: (string | false | null | undefined)[]) {
  return classes.filter(Boolean).join(" ");
}

export function Card({
  children,
  className,
}: {
  children: ReactNode;
  className?: string;
}) {
  return (
    <div
      className={cn(
        "rounded-2xl border border-slate-200/80 bg-white/90 p-5 shadow-[0_1px_2px_rgba(15,23,42,0.04),0_12px_32px_-24px_rgba(15,23,42,0.35)] backdrop-blur",
        className,
      )}
    >
      {children}
    </div>
  );
}

export function SectionHeading({
  eyebrow,
  title,
  description,
  action,
}: {
  eyebrow?: string;
  title: string;
  description?: string;
  action?: ReactNode;
}) {
  return (
    <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
      <div>
        {eyebrow ? (
          <p className="mb-1 text-xs font-semibold uppercase tracking-[0.18em] text-teal-700">
            {eyebrow}
          </p>
        ) : null}
        <h2 className="text-balance text-2xl font-semibold tracking-tight text-slate-950 sm:text-3xl">
          {title}
        </h2>
        {description ? (
          <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-600">{description}</p>
        ) : null}
      </div>
      {action ? <div className="shrink-0">{action}</div> : null}
    </div>
  );
}

export function StatCard({
  label,
  value,
  hint,
  tone = "default",
}: {
  label: string;
  value: string | number;
  hint?: string;
  tone?: "default" | "teal" | "amber" | "rose";
}) {
  const tones = {
    default: "border-slate-200 bg-white",
    teal: "border-teal-200 bg-teal-50/70",
    amber: "border-amber-200 bg-amber-50/70",
    rose: "border-rose-200 bg-rose-50/70",
  };
  return (
    <div className={cn("rounded-2xl border p-4 sm:p-5", tones[tone])}>
      <p className="text-xs font-medium uppercase tracking-wide text-slate-500">{label}</p>
      <p className="mt-2 text-2xl font-semibold tracking-tight text-slate-950 sm:text-3xl">
        {value}
      </p>
      {hint ? <p className="mt-1 text-xs leading-5 text-slate-500">{hint}</p> : null}
    </div>
  );
}

export function RiskBadge({ band }: { band?: string | null }) {
  const value = (band ?? "unknown").toLowerCase();
  const styles: Record<string, string> = {
    high: "border-rose-200 bg-rose-50 text-rose-700",
    moderate: "border-amber-200 bg-amber-50 text-amber-700",
    low: "border-teal-200 bg-teal-50 text-teal-700",
    unknown: "border-slate-200 bg-slate-50 text-slate-600",
  };
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1 rounded-full border px-2.5 py-1 text-xs font-semibold capitalize",
        styles[value] ?? styles.unknown,
      )}
    >
      <span className="h-1.5 w-1.5 rounded-full bg-current" />
      {band ?? "unknown"}
    </span>
  );
}

export function StatusBadge({ status }: { status: string }) {
  const styles: Record<string, string> = {
    open: "border-sky-200 bg-sky-50 text-sky-700",
    in_review: "border-violet-200 bg-violet-50 text-violet-700",
    scheduled: "border-teal-200 bg-teal-50 text-teal-700",
    closed: "border-slate-200 bg-slate-100 text-slate-600",
  };
  return (
    <span
      className={cn(
        "inline-flex rounded-full border px-2.5 py-1 text-xs font-medium capitalize",
        styles[status] ?? styles.open,
      )}
    >
      {status.replace("_", " ")}
    </span>
  );
}

export function BarList({
  data,
  colors,
  suffix = "",
}: {
  data: Record<string, number>;
  colors?: Record<string, string>;
  suffix?: string;
}) {
  const entries = Object.entries(data).sort((a, b) => b[1] - a[1]);
  const max = Math.max(1, ...entries.map(([, value]) => value));
  if (entries.length === 0) {
    return <p className="text-sm text-slate-500">No data.</p>;
  }
  return (
    <div className="space-y-3">
      {entries.map(([label, value]) => (
        <div key={label}>
          <div className="mb-1 flex items-center justify-between gap-3 text-sm">
            <span className="truncate text-slate-700">{label}</span>
            <span className="shrink-0 font-semibold text-slate-900">
              {value.toLocaleString()}
              {suffix}
            </span>
          </div>
          <div className="h-2 overflow-hidden rounded-full bg-slate-100">
            <div
              className={cn("h-full rounded-full", colors?.[label] ?? "bg-teal-600")}
              style={{ width: `${Math.max(3, (value / max) * 100)}%` }}
            />
          </div>
        </div>
      ))}
    </div>
  );
}

export function ProgressBar({
  value,
  label,
}: {
  value: number;
  label?: string;
}) {
  const pct = Math.max(0, Math.min(100, value * 100));
  const tone = pct >= 66 ? "bg-teal-600" : pct >= 40 ? "bg-amber-500" : "bg-rose-500";
  return (
    <div>
      <div className="mb-2 flex items-center justify-between text-sm">
        <span className="text-slate-600">{label ?? "Simulated engagement"}</span>
        <span className="font-semibold text-slate-950">{pct.toFixed(1)}%</span>
      </div>
      <div className="h-2.5 overflow-hidden rounded-full bg-slate-100">
        <div className={cn("h-full rounded-full", tone)} style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}

export function Disclaimer({ children }: { children?: ReactNode }) {
  return (
    <div className="rounded-2xl border border-amber-200 bg-amber-50/80 p-4 text-sm leading-6 text-amber-900">
      <span className="font-semibold">Screening support, not diagnosis. </span>
      {children ??
        "All records are synthetic. Priority is a deterministic ranking weight, engagement is a simulated prediction, and final clinical decisions rest with the qualified healthcare provider."}
    </div>
  );
}

export function LinkButton({
  href,
  children,
  variant = "primary",
}: {
  href: string;
  children: ReactNode;
  variant?: "primary" | "secondary" | "ghost";
}) {
  const variants = {
    primary:
      "bg-teal-700 text-white shadow-sm hover:bg-teal-800 focus-visible:outline-teal-700",
    secondary:
      "border border-slate-300 bg-white text-slate-800 hover:border-slate-400 hover:bg-slate-50",
    ghost: "text-teal-700 hover:text-teal-900",
  };
  return (
    <Link
      href={href}
      className={cn(
        "inline-flex items-center justify-center gap-2 rounded-xl px-4 py-2.5 text-sm font-semibold transition focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2",
        variants[variant],
      )}
    >
      {children}
    </Link>
  );
}

export function Field({ label, value }: { label: string; value: ReactNode }) {
  return (
    <div className="flex items-start justify-between gap-4 border-b border-slate-100 py-2.5 last:border-0">
      <span className="text-sm text-slate-500">{label}</span>
      <span className="text-right text-sm font-medium text-slate-900">{value ?? "—"}</span>
    </div>
  );
}
