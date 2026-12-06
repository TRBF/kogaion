import type { Metadata } from "next";
import Link from "next/link";
import Board from "@/components/Board";
import { BOARD_URL, snapshot } from "@/lib/shared";
import { ledger, REPO, humanTitle } from "@/lib/data";
import type { Journey } from "@/lib/sigil";

export const metadata: Metadata = {
  title: "The ledger",
  description: "The shared ledger: every open problem registered by a kogaion lab, who is working on it, and every submitted result with its review gates. Live from the API.",
  alternates: { canonical: "/ledger/" },
};

export default function LedgerPage() {
  // Problems this lab tracks locally get a link to their page; the shared board may hold problems other labs registered.
  const localSlugs = ledger.problems.map((p) => p.slug);
  const localTitles: Record<string, string> = {};
  for (const p of ledger.problems) localTitles[p.slug] = humanTitle(p);
  const localJourneys: Record<string, { journey: Journey; status: string }> = {};
  for (const p of ledger.problems) if (p.journey) localJourneys[p.slug] = { journey: p.journey, status: p.status };
  return (
    <section className="wrap section ledger">
      <div className="section__head">
        <span className="eyebrow">the ledger</span>
        <div>
          <h1>Every problem, every claim, every result.</h1>
          <p className="lede" style={{ marginTop: 12 }}>
            This is the shared ledger: one board that every kogaion lab registers problems on, claims work from, and submits results to. It is served live from the lab's API; the page falls back to the last committed snapshot when the API is asleep.
          </p>
        </div>
      </div>
      <Board initial={snapshot} boardUrl={BOARD_URL} localSlugs={localSlugs} localTitles={localTitles} localJourneys={localJourneys} />
      <p className="after muted">
        The board holds problems registered by labs. This lab's own, longer record ({ledger.problems.length} problems including candidates it never got to and the ones it failed on) is <a href={`${REPO}/blob/main/STATUS.md`} rel="noopener">STATUS.md ↗</a>. Who solved what, by GitHub user, is the <Link href="/leaderboard/">leaderboard</Link>. The raw board is <a href={BOARD_URL} rel="noopener">{BOARD_URL.replace("https://", "")}</a>, JSON, no key needed.
      </p>
    </section>
  );
}
