import type { Metadata } from "next";
import { GeistSans } from "geist/font/sans";
import { GeistMono } from "geist/font/mono";
import "./globals.css";
import Reveal from "@/components/Reveal";
import { REPO } from "@/lib/data";

export const metadata: Metadata = {
  icons: { icon: "/favicon.svg" },
  title: "kogaion",
  description: "An autonomous mathematics research lab that runs inside Claude Code and refuses to call anything solved until it survives adversarial review and Lean 4.",
  metadataBase: new URL("https://kogaion-one.vercel.app"),
  openGraph: { title: "kogaion", description: "Autonomous math research lab. Finds open problems, attacks them, verifies adversarially, formalizes in Lean 4.", type: "website" },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${GeistSans.variable} ${GeistMono.variable}`}>
      <body>
        <a className="skip" href="#main">Skip to content</a>
        <header className="nav">
          <a className="nav__brand" href="/"><span className="nav__px" aria-hidden="true" />kogaion</a>
          <nav className="nav__links mono">
            <a href="/#run">run it</a>
            <a href="/#results">what it found</a>
            <a href="/#how">how it works</a>
            <a href={REPO} rel="noopener">github ↗</a>
          </nav>
        </header>
        <main id="main">{children}</main>
        <footer className="foot">
          <p className="foot__warn">
            Every result on this site is machine-generated and needs review by a human expert before it is announced, cited, or believed. The lab's job is to make that review cheap.
          </p>
          <div className="foot__links mono">
            <a href={REPO} rel="noopener">source</a>
            <a href={`${REPO}/blob/main/STATUS.md`} rel="noopener">STATUS.md</a>
            <a href={`${REPO}/blob/main/docs/METHODOLOGY.md`} rel="noopener">methodology</a>
            <a href={`${REPO}/blob/main/ORCHESTRATOR.md`} rel="noopener">orchestrator prompt</a>
            <span className="muted">MIT</span>
          </div>
        </footer>
        <Reveal />
      </body>
    </html>
  );
}
