import type { Metadata, ResolvingMetadata } from "next";
import { notFound } from "next/navigation";
import Link from "next/link";
import Glyph from "@/components/Glyph";
import JsonLd from "@/components/JsonLd";
import Tex from "@/components/Tex";
import Orrery from "@/components/Orrery";
import { problemDescription, problemJsonLd } from "@/lib/seo";
import { sharedFor, ageDays, SHARED_STATUS_LABEL } from "@/lib/shared";
import { ledger, REPO, STATUS_LABEL, STATUS_MEANING, bySlug, humanTitle, fmtDate } from "@/lib/data";

export function generateStaticParams() {
  return ledger.problems.map((p) => ({ slug: p.slug }));
}

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }, parent: ResolvingMetadata): Promise<Metadata> {
  const { slug } = await params;
  const p = bySlug(slug);
  if (!p) return { title: "Not in the ledger", robots: { index: false } };
  const title = humanTitle(p);
  const description = problemDescription(p);
  // A page-level openGraph/twitter object replaces the layout's instead of merging with it, so the site image,
  // site name and card type are carried over from the resolved parent metadata.
  const { openGraph, twitter } = await parent;
  return {
    title,
    description,
    alternates: { canonical: `/p/${p.slug}/` },
    openGraph: { ...openGraph, type: "article", title, description, url: `/p/${p.slug}/`, ...(p.updated ? { modifiedTime: p.updated } : {}) },
    twitter: { ...twitter, card: "summary_large_image", title, description },
  };
}

function Block({ title, text }: { title: string; text: string }) {
  if (!text) return null;
  return (
    <div className="block">
      <h2>{title}</h2>
      <Tex text={text} />
    </div>
  );
}

export default async function ProblemPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const p = bySlug(slug);
  if (!p) notFound();
  const hist = [...p.history].reverse();
  const s = sharedFor(p);
  return (
    <article className="wrap prob">
      <JsonLd data={problemJsonLd(p)} />
      <div className="prob__crumb mono muted"><Link href="/#results">results</Link> / {p.slug}</div>
      <h1>{humanTitle(p)}</h1>
      <div className="prob__meta">
        <span className="tbl__status"><Glyph status={p.status} size={12} />{STATUS_LABEL[p.status] ?? p.status}</span>
        <span className="mono muted">{p.source_short}</span>
        {p.updated && <span className="mono muted">updated {fmtDate(p.updated)}</span>}
        <a className="mono" href={`${REPO}/tree/main/problems/${p.slug}`} rel="noopener">problems/{p.slug}/ ↗</a>
        {p.writeup_pdf && <a className="mono" href={`${REPO}/blob/main/problems/${p.slug}/writeup.pdf`} rel="noopener">write-up (PDF) ↗</a>}
      </div>
      <p className="meaning">{STATUS_MEANING[p.status]}</p>

      <div className="prob__grid">
        <div>
          <div className="block">
            <h2>Statement, as recorded from the source</h2>
            <Tex className="statement" text={p.statement || "No verbatim statement recorded in the ledger. See statement.md in the repository."} />
            {p.source && <p className="muted" style={{ marginTop: 12, fontSize: 13 }}>{p.source}</p>}
          </div>
          <Block title="Result" text={p.result_summary} />
          <Block title="Verification" text={p.verification_level} />
          <Block title="Claimed, pending verification" text={p.status === "UNVERIFIED" ? p.claimed_result : ""} />
          <Block title="Literature check" text={p.lit_verdict} />
          <Block title="Known partial results at intake" text={p.partial_results} />
          {p.blocked_on_human && <Block title="Question for a human" text={p.blocked_on_human} />}
        </div>
        <aside>
          <div className="block block--figure">
            <Orrery journey={p.journey} status={p.status} history={p.history} />
          </div>
          <div className="block">
            <h2>Scores</h2>
            <ul className="kv">
              <li><span className="mono muted">notability</span><span>{p.N ?? "—"} / 5</span></li>
              <li><span className="mono muted">tractability</span><span>{p.T ?? "—"}</span></li>
              <li><span className="mono muted">priority</span><span>{p.N != null && p.T != null ? Math.round(p.N * p.T * 100) / 100 : "—"}</span></li>
            </ul>
          </div>
          {s && (
            <div className="block">
              <h2>Shared ledger</h2>
              <ul className="kv">
                <li><span className="mono muted">status</span><span>{SHARED_STATUS_LABEL[s.status] ?? s.status.toLowerCase()}</span></li>
                <li><span className="mono muted">claims</span><span>{s.claims.length === 0 ? "none live" : s.claims.map((c) => `${c.lab} (${ageDays(c.since)} d)`).join(", ")}</span></li>
                {s.accepted && <li><span className="mono muted">accepted</span><span>from {s.accepted.lab}{s.accepted.flags.length ? ` · ${s.accepted.flags.join(", ")}` : ""}</span></li>}
                {s.assessment && s.assessment.labs > 0 && <li><span className="mono muted">labs</span><span>{s.assessment.labs} assessed it</span></li>}
              </ul>
            </div>
          )}
          <div className="block">
            <h2>History</h2>
            <ol className="hist">
              {hist.length === 0 && <li>No notes recorded.</li>}
              {hist.map((h, i) => (
                <li key={i}><time>{fmtDate(h.t)}</time>{h.note}</li>
              ))}
            </ol>
          </div>
        </aside>
      </div>
    </article>
  );
}
