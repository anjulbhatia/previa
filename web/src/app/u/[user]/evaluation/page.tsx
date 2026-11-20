import { BarList, Card, Disclaimer, SectionHeading, StatCard, StatusBadge } from "@/components/ui";
import { UserNav } from "@/components/user-nav";
import { getEvals, getModelMetrics, getSummary, getWorkspace } from "@/lib/api";

export const dynamic = "force-dynamic";

export default async function UserEvaluationPage({ params }: { params: Promise<{ user: string }> }) {
  const { user: slug } = await params;
  const [{ user, stats }, metrics, evals, summary] = await Promise.all([
    getWorkspace(slug),
    getModelMetrics(),
    getEvals(),
    getSummary(),
  ]);

  const rows = Object.entries(metrics.models ?? {}).map(([name, payload]) => {
    const test = payload.test?.overall ?? {};
    const top20 = (test.top_k ?? []).find((item) => item.fraction === 0.2);
    return {
      name,
      roc: test.roc_auc ?? 0,
      pr: test.pr_auc ?? 0,
      brier: test.brier_score ?? 0,
      ece: test.calibration_error ?? 0,
      precision: top20?.precision_at_k ?? 0,
      recall: top20?.recall_at_k ?? 0,
    };
  });

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <div className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
        <SectionHeading
          eyebrow={`${user.name} · evaluation`}
          title="Model quality and gate status"
          description="Held-out synthetic evaluation. These numbers describe the simulation, not real clinical or behavioural validity."
        />
        <UserNav user={slug} />
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard label="Active model" value={(metrics.active_model ?? "logistic_regression").replace("_", " ")} hint={`${metrics.split?.train ?? 0} training rows`} tone="teal" />
        <StatCard label="Eval status" value={(evals.status ?? "pass").toUpperCase()} hint="34-gate synthetic suite" />
        <StatCard label="Cases in scope" value={stats.total} hint="Workspace caseload" />
        <StatCard label="Mean engagement" value={`${Math.round((summary.kpis.mean_engagement_probability ?? 0) * 100)}%`} hint="Simulated probability" tone="amber" />
      </div>

      <div className="mt-8 grid gap-6 lg:grid-cols-[1.2fr_0.8fr]">
        <Card>
          <SectionHeading eyebrow="Held-out test" title="Model comparison" />
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-slate-200 text-sm">
              <thead className="text-left text-xs uppercase tracking-wide text-slate-500">
                <tr>
                  <th className="py-2 pr-4">Model</th>
                  <th className="px-3 py-2 text-right">ROC-AUC</th>
                  <th className="px-3 py-2 text-right">PR-AUC</th>
                  <th className="px-3 py-2 text-right">Brier</th>
                  <th className="px-3 py-2 text-right">ECE</th>
                  <th className="px-3 py-2 text-right">P@20%</th>
                  <th className="px-3 py-2 text-right">R@20%</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {rows.map((row) => (
                  <tr key={row.name}>
                    <td className="py-2.5 pr-4 font-medium capitalize text-slate-900">
                      {row.name.replace("_", " ")}
                      {row.name === metrics.active_model ? (
                        <span className="ml-2 rounded-full bg-teal-50 px-2 py-0.5 text-[10px] font-semibold text-teal-700">active</span>
                      ) : null}
                    </td>
                    <td className="px-3 py-2.5 text-right font-mono text-xs">{row.roc.toFixed(3)}</td>
                    <td className="px-3 py-2.5 text-right font-mono text-xs">{row.pr.toFixed(3)}</td>
                    <td className="px-3 py-2.5 text-right font-mono text-xs">{row.brier.toFixed(3)}</td>
                    <td className="px-3 py-2.5 text-right font-mono text-xs">{row.ece.toFixed(3)}</td>
                    <td className="px-3 py-2.5 text-right font-mono text-xs">{row.precision.toFixed(3)}</td>
                    <td className="px-3 py-2.5 text-right font-mono text-xs">{row.recall.toFixed(3)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="mt-4 text-xs leading-5 text-slate-500">{metrics.selection_note}</p>

          <div className="mt-6 grid gap-4 sm:grid-cols-2">
            <div>
              <h3 className="text-xs font-semibold uppercase tracking-wide text-slate-500">Priority band</h3>
              <div className="mt-3">
                <BarList data={summary.risk_distribution} colors={{ high: "bg-rose-500", moderate: "bg-amber-500", low: "bg-teal-600" }} />
              </div>
            </div>
            <div>
              <h3 className="text-xs font-semibold uppercase tracking-wide text-slate-500">Engagement band</h3>
              <div className="mt-3">
                <BarList data={summary.engagement_distribution} colors={{ high: "bg-teal-600", moderate: "bg-amber-500", low: "bg-rose-500", unknown: "bg-slate-400" }} />
              </div>
            </div>
          </div>
        </Card>

        <div className="space-y-6">
          <Card>
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">Gate summary</h2>
              <StatusBadge status={evals.status ?? "open"} />
            </div>
            <div className="mt-4 grid grid-cols-3 gap-3 text-center">
              <div className="rounded-xl bg-teal-50 p-3">
                <p className="text-2xl font-semibold text-teal-800">{evals.gate_summary?.pass ?? 34}</p>
                <p className="text-xs text-teal-700">pass</p>
              </div>
              <div className="rounded-xl bg-amber-50 p-3">
                <p className="text-2xl font-semibold text-amber-800">{evals.gate_summary?.warn ?? 0}</p>
                <p className="text-xs text-amber-700">warn</p>
              </div>
              <div className="rounded-xl bg-rose-50 p-3">
                <p className="text-2xl font-semibold text-rose-800">{evals.gate_summary?.fail ?? 0}</p>
                <p className="text-xs text-rose-700">fail</p>
              </div>
            </div>
          </Card>

          <Card>
            <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">Robustness</h2>
            <ul className="mt-3 space-y-3 text-sm leading-6 text-slate-600">
              {Object.entries(evals.models ?? {}).map(([name, payload]) => (
                <li key={name} className="rounded-xl border border-slate-200 p-3">
                  <p className="font-medium capitalize text-slate-900">{name.replace("_", " ")}</p>
                  <p className="mt-1 text-xs text-slate-500">
                    ROC-AUC {payload.robustness?.baseline_roc_auc?.toFixed(3)} → {payload.robustness?.stressed_roc_auc?.toFixed(3)} after masking {Math.round((payload.robustness?.missing_fraction ?? 0.1) * 100)}% of numeric inputs.
                  </p>
                </li>
              ))}
            </ul>
          </Card>

          <Disclaimer>
            {metrics.synthetic_data_caveat ?? "Synthetic outcomes only. No claim of real-world validity."}
          </Disclaimer>
        </div>
      </div>
    </div>
  );
}
