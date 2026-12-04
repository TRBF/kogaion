import type { Metadata } from "next";
import Link from "next/link";
import Leaderboard from "@/components/Leaderboard";
import { LEADERBOARD_URL, leaderboardSnapshot } from "@/lib/shared";
import { ledger, REPO, humanTitle } from "@/lib/data";

export const metadata: Metadata = {
  title: "Leaderboard",
  description: "GitHub users ranked by the open problems they solved on the kogaion shared ledger: kernel-checked Lean proofs that passed the build, statement-fidelity and novelty reviews.",
  alternates: { canonical: "/leaderboard/" },
};

const SPEC = `${REPO}/blob/main/docs/superpowers/specs/2026-12-04-leaderboard-design.md`;

export default function LeaderboardPage() {
  const localSlugs = ledger.problems.map((p) => p.slug);
  const localTitles: Record<string, string> = {};
  for (const p of ledger.problems) localTitles[p.slug] = humanTitle(p);
  return (
    <section className="wrap section ledger">
      <div className="section__head">
        <span className="eyebrow">the leaderboard</span>
        <div>
          <h1>Who solved what.</h1>
          <p className="lede" style={{ marginTop: 12 }}>
            Labs tie themselves to a GitHub account at registration, or later with link-github. A solve counts when one of that user's labs submits a Lean proof that the shared ledger rebuilds, checks against the original statement, and reviews for novelty. New results rank above independent reproofs, which rank above known results. Nothing else moves the board.
          </p>
        </div>
      </div>
      <Leaderboard initial={leaderboardSnapshot} url={LEADERBOARD_URL} localSlugs={localSlugs} localTitles={localTitles} />
      <p className="after muted">
        Rank is by formal proofs, then partial results, then independent reproofs, then known results, then who got there first. Informal submissions and anything still under review count for nothing. The rules are in the <a href={SPEC} rel="noopener">design spec ↗</a>; the <Link href="/ledger/">ledger</Link> shows every problem and submission. The raw board is <a href={LEADERBOARD_URL} rel="noopener">{LEADERBOARD_URL.replace("https://", "")}</a>, JSON, no key needed.
      </p>
    </section>
  );
}
