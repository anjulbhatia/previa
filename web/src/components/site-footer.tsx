import Link from "next/link";

export function SiteFooter() {
  return (
    <footer className="mt-16 border-t border-slate-200 bg-slate-950 text-slate-300">
      <div className="mx-auto grid max-w-7xl gap-8 px-4 py-10 sm:px-6 md:grid-cols-4 lg:px-8">
        <div className="md:col-span-2">
          <div className="flex items-center gap-2">
            <span className="grid h-8 w-8 place-items-center rounded-lg bg-teal-500 text-sm font-black text-slate-950">
              P
            </span>
            <span className="text-sm font-bold text-white">Previa</span>
          </div>
          <p className="mt-3 max-w-md text-sm leading-6 text-slate-400">
            Explainable AI for precision prevention and screening. Population
            prioritisation and simulated engagement support — not diagnosis.
          </p>
          <p className="mt-4 max-w-md text-xs leading-5 text-slate-500">
            All records, measurements and engagement outcomes are synthetic.
            No real patient or genomic data is used. Final clinical decisions
            rest with the qualified healthcare provider.
          </p>
        </div>
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.16em] text-slate-500">
            Interfaces
          </p>
          <ul className="mt-3 space-y-2 text-sm">
            <li><Link className="hover:text-white" href="/">Web explainer</Link></li>
            <li><Link className="hover:text-white" href="/p">Practitioner view</Link></li>
            <li><Link className="hover:text-white" href="/admin">Admin / cases</Link></li>
            <li><a className="hover:text-white" href="http://127.0.0.1:8000/docs">FastAPI docs</a></li>
          </ul>
        </div>
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.16em] text-slate-500">
            Technical
          </p>
          <ul className="mt-3 space-y-2 text-sm">
            <li><span className="text-slate-400">Rules</span> <span className="text-slate-200">deterministic</span></li>
            <li><span className="text-slate-400">Models</span> <span className="text-slate-200">LR + EBM</span></li>
            <li><span className="text-slate-400">Evals</span> <span className="text-slate-200">34 gates</span></li>
            <li><span className="text-slate-400">Store</span> <span className="text-slate-200">SQLite + Drizzle</span></li>
          </ul>
        </div>
      </div>
      <div className="border-t border-white/10">
        <div className="mx-auto flex max-w-7xl flex-col gap-2 px-4 py-4 text-xs text-slate-500 sm:flex-row sm:items-center sm:justify-between sm:px-6 lg:px-8">
          <span>Future Health Digital Innovation Challenge · Challenge 04</span>
          <span>Synthetic prototype · No clinical validity claimed</span>
        </div>
      </div>
    </footer>
  );
}
