import type { Metadata } from "next";
import { Space_Grotesk, Space_Mono } from "next/font/google";
import Link from "next/link";
import "./globals.css";
import Reveal from "@/components/Reveal";
import { REPO } from "@/lib/data";

const grotesk = Space_Grotesk({ subsets: ["latin"], weight: ["400", "500", "600", "700"], variable: "--font-grotesk", display: "swap" });
const mono = Space_Mono({ subsets: ["latin"], weight: ["400", "700"], variable: "--font-mono", display: "swap" });

export const metadata: Metadata = {
  icons: { icon: `${process.env.NEXT_PUBLIC_BASE_PATH || ""}/favicon.svg` },
  title: "kogaion",
  description: "An autonomous mathematics research lab that runs inside Claude Code and refuses to call anything solved until it survives adversarial review and Lean 4.",
  metadataBase: new URL("https://trbf.github.io/kogaion/"),
  openGraph: { title: "kogaion", description: "Autonomous math research lab. Finds open problems, attacks them, verifies adversarially, formalizes in Lean 4.", type: "website" },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${grotesk.variable} ${mono.variable}`}>
      <body>
        <a className="skip" href="#main">Skip to content</a>
        <header className="nav">
          <Link className="nav__brand" href="/"><span className="nav__px" aria-hidden="true" /><span className="nav__k">k</span><span className="nav__name">kogaion</span></Link>
          <nav className="nav__links mono">
            <Link href="/#run">run it</Link>
            <Link href="/#results">what it found</Link>
            <Link href="/#how">how it works</Link>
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
