import type { Metadata, Viewport } from "next";
import { Space_Grotesk, Space_Mono } from "next/font/google";
import Link from "next/link";
import "./globals.css";
import "katex/dist/katex.min.css";
import Reveal from "@/components/Reveal";
import JsonLd from "@/components/JsonLd";
import { REPO } from "@/lib/data";
import { DESCRIPTION, SITE_NAME, SITE_URL, TAGLINE, siteJsonLd } from "@/lib/seo";

const grotesk = Space_Grotesk({ subsets: ["latin"], weight: ["400", "500", "600", "700"], variable: "--font-grotesk", display: "swap" });
const mono = Space_Mono({ subsets: ["latin"], weight: ["400"], variable: "--font-mono", display: "swap" });

export const metadata: Metadata = {
  metadataBase: new URL(`${SITE_URL}/`),
  title: { default: `${SITE_NAME}: ${TAGLINE.toLowerCase()}`, template: `%s · ${SITE_NAME}` },
  description: DESCRIPTION,
  applicationName: SITE_NAME,
  authors: [{ name: SITE_NAME, url: `${SITE_URL}/` }],
  creator: SITE_NAME,
  keywords: ["open problems", "mathematics", "AI research lab", "Lean 4", "formal verification", "Claude Code", "automated theorem proving", "conjectures"],
  referrer: "strict-origin-when-cross-origin",
  formatDetection: { telephone: false },
  openGraph: { type: "website", siteName: SITE_NAME, locale: "en_US", url: `${SITE_URL}/`, title: `${SITE_NAME}: ${TAGLINE.toLowerCase()}`, description: DESCRIPTION },
  twitter: { card: "summary_large_image", title: `${SITE_NAME}: ${TAGLINE.toLowerCase()}`, description: DESCRIPTION },
  robots: { index: true, follow: true, googleBot: { index: true, follow: true, "max-image-preview": "large", "max-snippet": -1 } },
};

export const viewport: Viewport = { themeColor: "#ffffff", colorScheme: "light", width: "device-width", initialScale: 1 };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${grotesk.variable} ${mono.variable}`}>
      <body>
        {/* Marks the document as scripted before first paint, so the scroll-reveal styles only hide content when JS will reveal it.
            Without JS (and for crawlers that do not run it) everything is visible. */}
        <script dangerouslySetInnerHTML={{ __html: "document.documentElement.classList.add('js')" }} />
        <JsonLd data={siteJsonLd()} />
        <a className="skip" href="#main">Skip to content</a>
        <header className="nav">
          <Link className="nav__brand" href="/"><span className="nav__k">k</span><span className="nav__px" aria-hidden="true" /><span className="sr-only">kogaion</span></Link>
          <nav className="nav__links mono">
            <Link href="/#run">run it</Link>
            <Link href="/#results">what it found</Link>
            <Link href="/#how">how it works</Link>
            <Link href="/ledger/">ledger</Link>
            <Link href="/leaderboard/">leaderboard</Link>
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
