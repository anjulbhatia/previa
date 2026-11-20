import Link from "next/link";

const links = [
  { href: "/", label: "Overview" },
  { href: "/p", label: "Practitioner" },
  { href: "/u/Dr-Noor", label: "Users" },
  { href: "/admin", label: "Admin" },
];

export function SiteNav() {
  return (
    <header className="sticky top-0 z-50 border-b border-slate-200/80 bg-white/85 backdrop-blur-xl">
      <div className="mx-auto flex h-16 max-w-7xl items-center justify-between gap-4 px-4 sm:px-6 lg:px-8">
        <Link href="/" className="flex items-center gap-2.5">
          <span className="grid h-9 w-9 place-items-center rounded-xl bg-gradient-to-br from-teal-600 to-emerald-800 text-sm font-black text-white shadow-sm">
            P
          </span>
          <span className="leading-tight">
            <span className="block text-sm font-bold tracking-tight text-slate-950">Previa</span>
            <span className="block text-[10px] font-medium uppercase tracking-[0.16em] text-teal-700">
              Precision prevention
            </span>
          </span>
        </Link>

        <nav className="hidden items-center gap-1 md:flex">
          {links.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className="rounded-lg px-3 py-2 text-sm font-medium text-slate-600 transition hover:bg-slate-100 hover:text-slate-950"
            >
              {link.label}
            </Link>
          ))}
          <Link
            href="/t/1"
            className="ml-2 rounded-xl bg-teal-700 px-4 py-2 text-sm font-semibold text-white shadow-sm transition hover:bg-teal-800"
          >
            Track a case
          </Link>
        </nav>

        <details className="relative md:hidden">
          <summary className="cursor-pointer list-none rounded-lg border border-slate-200 px-3 py-2 text-sm font-semibold text-slate-700">
            Menu
          </summary>
          <div className="absolute right-0 mt-2 w-52 rounded-2xl border border-slate-200 bg-white p-2 shadow-xl">
            {links.map((link) => (
              <Link
                key={link.href}
                href={link.href}
                className="block rounded-lg px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
              >
                {link.label}
              </Link>
            ))}
            <Link
              href="/t/1"
              className="mt-1 block rounded-lg bg-teal-700 px-3 py-2 text-sm font-semibold text-white"
            >
              Track a case
            </Link>
          </div>
        </details>
      </div>
    </header>
  );
}
