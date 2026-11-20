import type { Metadata } from "next";

import { SiteFooter } from "@/components/site-footer";
import { SiteNav } from "@/components/site-nav";

import "./globals.css";

export const metadata: Metadata = {
  title: {
    default: "Previa — Precision prevention, explained",
    template: "%s · Previa",
  },
  description:
    "Explainable preventive prioritisation, care-gap detection and simulated engagement support for population health. Synthetic prototype; not diagnosis.",
  applicationName: "Previa",
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body className="antialiased">
        <SiteNav />
        <main className="min-h-[70vh]">{children}</main>
        <SiteFooter />
      </body>
    </html>
  );
}
