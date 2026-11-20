import Link from "next/link";

import { getEvals, getHealth, getSummary } from "@/lib/api";
import { Card, LinkButton, RiskBadge, SectionHeading, StatCard } from "@/components/ui";

const features = [
  {
    title: "Transparent priority",
    body: "Every preventive flag carries its source variable, plain-language reason and additive point weight. No unexplained composite scores.",
    accent: "from-teal-600 to-emerald-700",
    points: ["BMI / waist cutoffs", "Diet diversity", "Family history"],
  },
  {
    title: "Care-gap detection",
    body: "Age-aware recall logic separates overdue, due soon, up to date and unknown. Missing history is surfaced, never treated as normal.",
    accent: "from-sky-600 to-cyan-700",
    points: ["Well-Child cadence", "Adult screening", "Unknown = visible"],
  },
  {
    title: "Personalised pathways",
    body: "The right next step for a child or adult, with timing where guidance supports it and human review where evidence is thin.",
    accent: "from-violet-600 to-indigo-700",
    points: ["Growth & nutrition", "Comprehensive screen", "Recall plan"],
  },
  {
    title: "Culturally appropriate engagement",
    body: "Choice-based, caregiver-friendly messages in English and Hindi. Predicted engagement is never treated as consent.",
    accent: "from-amber-500 to-orange-600",
    points: ["English + Hindi", "WhatsApp / App", "Right to decline"],
  },
  {
    title: "Population safeguards",
    body: "Subgroup sample sizes, missingness and small-cell suppression are visible. Absence of a warning is not a fairness claim.",
    accent: "from-rose-500 to-pink-600",
    points: ["Cells < 100 hidden", "Segment reach", "Disparity review"],
  },
  {
    title: "Outcome-based evaluation",
    body: "Calibration, top-k capacity and stability are gated on a held-out split. All metrics are explicitly synthetic.",
    accent: "from-slate-700 to-slate-900",
    points: ["34 eval gates", "Brier + ECE", "Missingness stress"],
  },
];

const steps = [
  {
    n: "01",
    title: "Validated data",
    body: "Six linked synthetic CSVs are loaded, key-checked, joined to one row per person and profiled.",
  },
  {
    n: "02",
    title: "Deterministic rules",
    body: "An explainable engine scores preventive priority and care gaps independently of the ML model.",
  },
  {
    n: "03",
    title: "Engagement model",
    body: "Logistic Regression and EBM predict simulated completion after invitation, with calibration and subgroup checks.",
  },
  {
    n: "04",
    title: "One service layer",
    body: "FastAPI, Streamlit, FastMCP and this Next.js app share the same service functions and artifacts.",
  },
];

function Icon({ path }: { path: string }) {
  return (
    <svg viewBox="0 0 24 24" fill="none" className="h-5 w-5" aria-hidden="true">
      <path d={path} stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

export default async function HomePage() {
  const [summary, health, evals] = await Promise.all([getSummary(), getHealth(), getEvals()]);
  const kpis = summary.kpis;
  const gate = evals.gate_summary ?? {};

  return (
    <div>
      <section className="relative overflow-hidden border-b border-slate-200">
        <div className="grid-pattern absolute inset-0 opacity-70" />
        <div className="relative mx-auto grid max-w-7xl gap-10 px-4 py-16 sm:px-6 lg:grid-cols-[1.15fr_0.85fr] lg:px-8 lg:py-24">
          <div>
            <span className="inline-flex items-center gap-2 rounded-full border border-teal-200 bg-teal-50 px-3 py-1 text-xs font-semibold text-teal-800">
              <span className="h-1.5 w-1.5 rounded-full bg-teal-600" />
              Future Health · Challenge 04 · Precision Prevention
            </span>
            <h1 className="mt-5 text-balance text-4xl font-semibold tracking-tight text-slate-950 sm:text-5xl lg:text-6xl">
              Precision prevention,
              <span className="block bg-gradient-to-r from-teal-700 via-emerald-700 to-slate-900 bg-clip-text text-transparent">
                explained end to end.
              </span>
            </h1>
            <p className="mt-5 max-w-2xl text-pretty text-base leading-7 text-slate-600 sm:text-lg">
              Previa turns population health signals into transparent preventive
              priorities, care-gap flags, personalised pathways and culturally
              appropriate engagement support. Two intelligences stay separate:
              deterministic priority and simulated engagement.
            </p>
            <div className="mt-8 flex flex-wrap gap-3">
              <LinkButton href="/p">Explore the practitioner view</LinkButton>
              <LinkButton href="/t/1" variant="secondary">Open a tracked case</LinkButton>
              <LinkButton href="/admin" variant="ghost">Admin console</LinkButton>
            </div>
            <dl className="mt-10 grid max-w-xl grid-cols-2 gap-4 text-sm sm:grid-cols-4">
              <div>
                <dt className="text-slate-500">People</dt>
                <dd className="mt-1 text-xl font-semibold text-slate-950">100,000</dd>
              </div>
              <div>
                <dt className="text-slate-500">Features</dt>
                <dd className="mt-1 text-xl font-semibold text-slate-950">51</dd>
              </div>
              <div>
                <dt className="text-slate-500">Models</dt>
                <dd className="mt-1 text-xl font-semibold text-slate-950">LR + EBM</dd>
              </div>
              <div>
                <dt className="text-slate-500">Eval gates</dt>
                <dd className="mt-1 text-xl font-semibold text-slate-950">
                  {gate.pass ?? 34}/{((gate.pass ?? 34) + (gate.warn ?? 0) + (gate.fail ?? 0))}
                </dd>
              </div>
            </dl>
          </div>

          <div className="relative">
            <div className="absolute -inset-4 rounded-[2rem] bg-gradient-to-br from-teal-200/60 via-emerald-100/30 to-indigo-200/40 blur-2xl" />
            <Card className="relative overflow-hidden border-slate-200/80 p-6 sm:p-7">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-xs font-semibold uppercase tracking-[0.18em] text-teal-700">
                    Live snapshot
                  </p>
                  <h2 className="mt-1 text-lg font-semibold text-slate-950">Population signal</h2>
                </div>
                <span className="rounded-full border border-slate-200 bg-slate-50 px-2.5 py-1 text-xs font-medium text-slate-600">
                  {health.status === "ok" ? "API connected" : "Demo data"}
                </span>
              </div>

              <div className="mt-5 grid grid-cols-2 gap-3">
                <div className="rounded-xl bg-slate-950 p-4 text-white">
                  <p className="text-[11px] uppercase tracking-wide text-slate-400">High priority</p>
                  <p className="mt-1 text-3xl font-semibold">{kpis.high_priority_pct}%</p>
                  <p className="mt-1 text-xs text-slate-400">{kpis.high_priority.toLocaleString()} of {summary.sampled_individuals.toLocaleString()} scored</p>
                </div>
                <div className="rounded-xl border border-slate-200 bg-white p-4">
                  <p className="text-[11px] uppercase tracking-wide text-slate-500">Overdue care</p>
                  <p className="mt-1 text-3xl font-semibold text-rose-700">{kpis.care_gaps_pct}%</p>
                  <p className="mt-1 text-xs text-slate-500">{kpis.care_gaps.toLocaleString()} potentially overdue</p>
                </div>
              </div>

              <div className="mt-5 space-y-3">
                {Object.entries(summary.risk_distribution)
                  .sort((a, b) => b[1] - a[1])
                  .map(([band, count]) => {
                    const max = Math.max(...Object.values(summary.risk_distribution));
                    return (
                      <div key={band}>
                        <div className="mb-1 flex items-center justify-between text-sm">
                          <span className="capitalize text-slate-600">{band} priority</span>
                          <span className="font-medium text-slate-900">{count.toLocaleString()}</span>
                        </div>
                        <div className="h-2 overflow-hidden rounded-full bg-slate-100">
                          <div
                            className={
                              band === "high"
                                ? "h-full rounded-full bg-rose-500"
                                : band === "moderate"
                                  ? "h-full rounded-full bg-amber-500"
                                  : "h-full rounded-full bg-teal-600"
                            }
                            style={{ width: `${Math.max(4, (count / max) * 100)}%` }}
                          />
                        </div>
                      </div>
                    );
                  })}
              </div>

              <div className="mt-5 flex items-center justify-between rounded-xl border border-slate-200 bg-slate-50 px-3 py-2.5 text-sm">
                <span className="text-slate-500">Active model</span>
                <span className="font-semibold text-slate-900">
                  {(health.active_model ?? "logistic_regression").replace("_", " ")}
                </span>
              </div>
              <p className="mt-3 text-xs leading-5 text-slate-500">
                {summary.sample_note} Synthetic outcomes only.
              </p>
            </Card>
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-7xl px-4 py-14 sm:px-6 lg:px-8">
        <SectionHeading
          eyebrow="System at a glance"
          title="A complete vertical slice, not a notebook"
          description="The same service functions power the API, dashboard, MCP tools and this web interface. Every result keeps priority and engagement separate."
        />
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <StatCard label="Population" value="100,000" hint="Synthetic people across six linked tables." tone="teal" />
          <StatCard label="High-priority share" value={`${kpis.high_priority_pct}%`} hint="Deterministic rule-engine band on a 2,000-person sample." tone="rose" />
          <StatCard label="Care gaps" value={kpis.care_gaps.toLocaleString()} hint="Overdue on the sample; unknown dates are reported separately." tone="amber" />
          <StatCard label="Mean engagement" value={`${Math.round((kpis.mean_engagement_probability ?? 0) * 100)}%`} hint="Simulated probability; never used to deprioritise care." />
        </div>
      </section>

      <section id="features" className="border-y border-slate-200 bg-white/60">
        <div className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
          <SectionHeading
            eyebrow="Capabilities"
            title="Six things the system must get right"
            description="Each maps directly onto the five challenge requirements plus the evaluation discipline needed to keep the prototype honest."
          />
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {features.map((feature) => (
              <Card key={feature.title} className="group flex flex-col">
                <div className={`mb-4 grid h-10 w-10 place-items-center rounded-xl bg-gradient-to-br ${feature.accent} text-white shadow-sm`}>
                  <Icon path="M5 12l4-4 4 4 3-3 3 3M4 20h16" />
                </div>
                <h3 className="text-base font-semibold text-slate-950">{feature.title}</h3>
                <p className="mt-2 flex-1 text-sm leading-6 text-slate-600">{feature.body}</p>
                <div className="mt-4 flex flex-wrap gap-1.5">
                  {feature.points.map((point) => (
                    <span key={point} className="rounded-full border border-slate-200 bg-slate-50 px-2 py-0.5 text-[11px] font-medium text-slate-600">
                      {point}
                    </span>
                  ))}
                </div>
              </Card>
            ))}
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
        <div className="grid gap-10 lg:grid-cols-[0.9fr_1.1fr]">
          <div>
            <SectionHeading
              eyebrow="Methodology"
              title="Rules, models and safeguards in one flow"
              description="Prevention decisions need reasons. The deterministic engine explains why someone may benefit; the ML model only estimates simulated engagement with an invitation."
            />
            <Card className="border-slate-200 bg-slate-950 text-slate-100">
              <p className="text-xs font-semibold uppercase tracking-[0.18em] text-teal-300">
                Two outputs, never conflated
              </p>
              <div className="mt-4 space-y-4">
                <div className="rounded-xl border border-white/10 bg-white/5 p-4">
                  <div className="flex items-center justify-between">
                    <h3 className="font-semibold text-white">Preventive priority</h3>
                    <span className="rounded-full bg-rose-500/20 px-2 py-0.5 text-xs font-medium text-rose-200">rule engine</span>
                  </div>
                  <p className="mt-2 text-sm leading-6 text-slate-300">
                    Additive, capped at 100. Shows BMI, waist, diet diversity,
                    family history, anaemia and overdue care with points. Not a
                    probability and not a diagnosis.
                  </p>
                </div>
                <div className="rounded-xl border border-white/10 bg-white/5 p-4">
                  <div className="flex items-center justify-between">
                    <h3 className="font-semibold text-white">Engagement probability</h3>
                    <span className="rounded-full bg-teal-500/20 px-2 py-0.5 text-xs font-medium text-teal-200">ML model</span>
                  </div>
                  <p className="mt-2 text-sm leading-6 text-slate-300">
                    Calibrated estimate of simulated completion after invitation.
                    A low value triggers more support, never lower priority.
                  </p>
                </div>
              </div>
            </Card>
          </div>

          <div className="space-y-3">
            {steps.map((step) => (
              <div key={step.n} className="flex gap-4 rounded-2xl border border-slate-200 bg-white p-5">
                <span className="grid h-10 w-10 shrink-0 place-items-center rounded-xl bg-teal-50 text-sm font-bold text-teal-800">
                  {step.n}
                </span>
                <div>
                  <h3 className="font-semibold text-slate-950">{step.title}</h3>
                  <p className="mt-1 text-sm leading-6 text-slate-600">{step.body}</p>
                </div>
              </div>
            ))}
            <div className="rounded-2xl border border-amber-200 bg-amber-50 p-5 text-sm leading-6 text-amber-900">
              <span className="font-semibold">Evaluation gate status: </span>
              <span className="capitalize">{evals.status ?? "pass"}</span>
              {" — "}
              {gate.pass ?? 34} passed, {gate.warn ?? 0} warnings, {gate.fail ?? 0} failures on synthetic data.
            </div>
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-7xl px-4 pb-6 sm:px-6 lg:px-8">
        <div className="relative overflow-hidden rounded-3xl border border-teal-200 bg-gradient-to-br from-teal-700 via-emerald-800 to-slate-950 px-6 py-12 text-white sm:px-10">
          <div className="absolute inset-0 grid-pattern opacity-20" />
          <div className="relative flex flex-col gap-6 md:flex-row md:items-center md:justify-between">
            <div>
              <p className="text-xs font-semibold uppercase tracking-[0.18em] text-teal-200">
                Start with the interfaces
              </p>
              <h2 className="mt-2 text-2xl font-semibold tracking-tight sm:text-3xl">
                Explore the population, or open a case.
              </h2>
              <p className="mt-2 max-w-xl text-sm leading-6 text-teal-100">
                The web app reads the FastAPI service. If it is not running, the
                interface falls back to the bundled synthetic snapshot so the
                reviewer flow still works.
              </p>
            </div>
            <div className="flex flex-wrap gap-3">
              <Link href="/p" className="rounded-xl bg-white px-4 py-2.5 text-sm font-semibold text-teal-900 hover:bg-teal-50">
                Practitioner dashboard
              </Link>
              <Link href="/admin" className="rounded-xl border border-white/30 px-4 py-2.5 text-sm font-semibold text-white hover:bg-white/10">
                Admin console
              </Link>
            </div>
          </div>
        </div>
        <div className="mt-6 flex flex-wrap items-center gap-3 text-sm text-slate-500">
          <span>Example priority bands:</span>
          <RiskBadge band="high" />
          <RiskBadge band="moderate" />
          <RiskBadge band="low" />
        </div>
      </section>
    </div>
  );
}
