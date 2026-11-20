import Link from "next/link";

import { getAssessment, getCase } from "@/lib/api";
import {
  Card,
  Disclaimer,
  Field,
  ProgressBar,
  RiskBadge,
  SectionHeading,
  StatusBadge,
} from "@/components/ui";

export const dynamic = "force-dynamic";

export default async function CasePage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const caseRecord = await getCase(id);
  if (!caseRecord) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-20 text-center">
        <h1 className="text-2xl font-semibold text-slate-950">Case not found</h1>
        <p className="mt-2 text-sm text-slate-600">The synthetic case id could not be loaded.</p>
        <Link href="/admin" className="mt-6 inline-block rounded-xl bg-teal-700 px-4 py-2 text-sm font-semibold text-white">
          Back to admin
        </Link>
      </div>
    );
  }
  const assessment = await getAssessment(caseRecord.person_id);
  const priority = assessment.priority;
  const rule = assessment.rule_engine;
  const engagement = assessment.engagement;

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <nav className="mb-5 flex items-center gap-2 text-xs text-slate-500">
        <Link href="/" className="hover:text-slate-800">Overview</Link>
        <span>/</span>
        <Link href="/admin" className="hover:text-slate-800">Cases</Link>
        <span>/</span>
        <span className="text-slate-800">Case {caseRecord.id}</span>
      </nav>

      <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.18em] text-teal-700">
            Case tracking · synthetic person {caseRecord.person_id}
          </p>
          <h1 className="mt-1 text-2xl font-semibold tracking-tight text-slate-950 sm:text-3xl">
            {caseRecord.title}
          </h1>
          <div className="mt-3 flex flex-wrap items-center gap-2">
            <RiskBadge band={priority.band} />
            <StatusBadge status={caseRecord.status} />
            <span className="rounded-full border border-slate-200 bg-white px-2.5 py-1 text-xs font-medium text-slate-600">
              Owner: {caseRecord.owner_name ?? "Unassigned"}
            </span>
          </div>
        </div>
        <div className="flex flex-wrap gap-2">
          <Link href={`/u/Dr-Noor/cases`} className="rounded-xl border border-slate-300 bg-white px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50">
            User cases
          </Link>
          <Link href="/admin" className="rounded-xl bg-teal-700 px-4 py-2 text-sm font-semibold text-white hover:bg-teal-800">
            Manage cases
          </Link>
        </div>
      </div>

      <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Card className="bg-slate-950 text-white">
          <p className="text-xs uppercase tracking-wide text-slate-400">Priority score</p>
          <p className="mt-1 text-4xl font-semibold">{priority.score}<span className="text-lg text-slate-400">/100</span></p>
          <p className="mt-2 text-xs text-slate-400">{priority.band} band · deterministic ranking weight</p>
        </Card>
        <Card>
          <p className="text-xs uppercase tracking-wide text-slate-500">Care gap</p>
          <p className="mt-1 text-xl font-semibold text-slate-950">{rule.care_gap_status}</p>
          <p className="mt-2 line-clamp-2 text-xs leading-5 text-slate-500">{rule.care_gap_reason}</p>
        </Card>
        <Card>
          <p className="text-xs uppercase tracking-wide text-slate-500">Diet diversity</p>
          <p className="mt-1 text-xl font-semibold text-slate-950">{rule.dds_score}/{rule.dds_max}</p>
          <p className="mt-2 text-xs text-slate-500">{rule.dds_status} · prototype group count</p>
        </Card>
        <Card>
          <p className="text-xs uppercase tracking-wide text-slate-500">Engagement</p>
          <p className="mt-1 text-xl font-semibold text-slate-950">
            {engagement.probability === null ? "n/a" : `${(engagement.probability * 100).toFixed(1)}%`}
          </p>
          <p className="mt-2 text-xs text-slate-500">Simulated; never lowers priority</p>
        </Card>
      </div>

      <div className="mt-8 grid gap-6 lg:grid-cols-[1.35fr_0.65fr]">
        <div className="space-y-6">
          <Card>
            <SectionHeading eyebrow="Explainability" title="Why this person is flagged" description="Every factor lists its observed value, threshold or rule, and point contribution." />
            <div className="space-y-3">
              {rule.factors.length === 0 ? (
                <p className="text-sm text-slate-500">No elevated risk factors detected.</p>
              ) : (
                rule.factors.map((factor) => (
                  <div key={factor.label} className="rounded-xl border border-slate-200 bg-slate-50/60 p-4">
                    <div className="flex items-start justify-between gap-4">
                      <div>
                        <p className="font-medium text-slate-900">{factor.label}</p>
                        <p className="mt-1 text-sm leading-6 text-slate-600">{factor.detail}</p>
                      </div>
                      <span className="shrink-0 rounded-full border border-rose-200 bg-rose-50 px-2.5 py-1 text-xs font-semibold text-rose-700">
                        +{factor.weight}
                      </span>
                    </div>
                  </div>
                ))
              )}
            </div>
          </Card>

          <Card>
            <SectionHeading eyebrow="Pathway" title="Recommended next step" />
            <div className="rounded-xl border border-teal-200 bg-teal-50/70 p-4">
              <p className="font-semibold text-teal-950">{rule.pathway?.label ?? priority.pathway}</p>
              <p className="mt-1 text-sm text-teal-800">{rule.pathway?.timing}</p>
              <ul className="mt-3 space-y-1.5 text-sm leading-6 text-teal-900">
                {(rule.pathway?.actions ?? []).map((action) => (
                  <li key={action} className="flex gap-2">
                    <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-teal-600" />
                    {action}
                  </li>
                ))}
              </ul>
            </div>
            <div className="mt-4 grid gap-3 sm:grid-cols-2">
              <div className="rounded-xl border border-slate-200 p-3 text-sm">
                <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Recall</p>
                <p className="mt-1 text-slate-700">{rule.pathway?.recall ?? "See care-gap panel"}</p>
              </div>
              <div className="rounded-xl border border-slate-200 p-3 text-sm">
                <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Follow-up</p>
                <p className="mt-1 text-slate-700">{rule.pathway?.follow_up ?? "Confirm attendance"}</p>
              </div>
            </div>
          </Card>

          <Card>
            <SectionHeading eyebrow="Engagement" title="Simulated probability and drivers" />
            <ProgressBar value={engagement.probability ?? 0} />
            <p className="mt-2 text-xs text-slate-500">
              {engagement.model_name ?? "logistic_regression"} v{engagement.model_version ?? "0.1.0"} · synthetic outcome
            </p>
            <div className="mt-4 overflow-hidden rounded-xl border border-slate-200">
              <table className="min-w-full divide-y divide-slate-200 text-sm">
                <thead className="bg-slate-50 text-left text-xs uppercase tracking-wide text-slate-500">
                  <tr>
                    <th className="px-3 py-2">Feature</th>
                    <th className="px-3 py-2 text-right">Contribution</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {(engagement.top_factors ?? []).slice(0, 8).map((factor) => (
                    <tr key={factor.feature}>
                      <td className="px-3 py-2 text-slate-700">{factor.feature.replaceAll("_", " ")}</td>
                      <td className={`px-3 py-2 text-right font-mono text-xs ${factor.contribution >= 0 ? "text-teal-700" : "text-rose-700"}`}>
                        {factor.contribution >= 0 ? "+" : ""}{factor.contribution.toFixed(3)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <p className="mt-3 text-xs leading-5 text-slate-500">{engagement.note}</p>
          </Card>

          <Card>
            <SectionHeading eyebrow="Engagement copy" title="Suggested message for human review" />
            <blockquote className="rounded-xl border-l-4 border-teal-600 bg-slate-50 p-4 text-sm leading-7 text-slate-700">
              {assessment.message.text}
            </blockquote>
            <p className="mt-3 text-xs text-slate-500">{assessment.message.note}</p>
          </Card>
        </div>

        <div className="space-y-6">
          <Card>
            <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">Case record</h2>
            <div className="mt-2">
              <Field label="Case id" value={`#${caseRecord.id}`} />
              <Field label="Person" value={<span className="font-mono">{caseRecord.person_id}</span>} />
              <Field label="Status" value={<StatusBadge status={caseRecord.status} />} />
              <Field label="Priority" value={<RiskBadge band={caseRecord.priority} />} />
              <Field label="Owner" value={caseRecord.owner_name ?? "Unassigned"} />
              <Field label="Notes" value={caseRecord.note_count ?? 0} />
              <Field label="Created" value={caseRecord.created_at.slice(0, 10)} />
              <Field label="Updated" value={caseRecord.updated_at.slice(0, 10)} />
            </div>
            <p className="mt-3 rounded-xl bg-slate-50 p-3 text-sm leading-6 text-slate-600">
              {caseRecord.summary ?? "No summary recorded."}
            </p>
          </Card>

          <Card>
            <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">Person context</h2>
            <div className="mt-2">
              <Field label="Age" value={`${assessment.person.age_years} y`} />
              <Field label="Sex" value={assessment.person.sex} />
              <Field label="Language" value={assessment.person.preferred_language} />
              <Field label="Settlement" value={assessment.person.settlement_type} />
              <Field label="Consent" value={assessment.person.outreach_consent_status} />
              <Field label="Access barrier" value={assessment.person.reported_access_barrier} />
              <Field label="Channel" value={assessment.person.preferred_contact_channel} />
            </div>
          </Card>

          <Card>
            <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">Safeguards</h2>
            <ul className="mt-3 space-y-2 text-sm leading-6 text-slate-600">
              {(rule.safeguards_notes ?? []).map((note) => (
                <li key={note} className="flex gap-2">
                  <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-amber-500" />
                  {note}
                </li>
              ))}
            </ul>
          </Card>

          <Disclaimer>{assessment.disclaimer}</Disclaimer>
        </div>
      </div>
    </div>
  );
}
