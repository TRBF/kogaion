import type { Metadata } from "next";
import Certificate from "@/components/Certificate";
import Counter from "@/components/Counter";
import Glyph from "@/components/Glyph";
import Sigil from "@/components/Sigil";
import CopyBlock from "@/components/CopyBlock";
import Link from "next/link";
import SharedBadge from "@/components/SharedBadge";
import SharedLine from "@/components/SharedLine";
import { unreviewed, sharedProblemById, gateText, safeUrl } from "@/lib/shared";
import { ledger, installs, REPO, STATUS_LABEL, BLURBS, results, humanTitle, firstSentence, fmtDate } from "@/lib/data";

export const metadata: Metadata = { alternates: { canonical: "/" } };

const INSTALL_AGENT = `Install kogaion: fetch https://raw.githubusercontent.com/TRBF/kogaion/main/INSTALL.md and follow it.`;
const INSTALL_PLUGIN = `/plugin marketplace add TRBF/kogaion\n/plugin install kogaion@kogaion\n/kogaion:setup`;
const INSTALL = `curl -fsSL https://raw.githubusercontent.com/TRBF/kogaion/main/install.sh | bash`;
const INSTALL_WIN = `irm https://raw.githubusercontent.com/TRBF/kogaion/main/install.ps1 | iex`;

export default function Home() {
  const res = results();
  const formal = ledger.counts.SOLVED_FORMAL ?? 0;
  const partial = ledger.counts.PARTIAL ?? 0;
  const pending = unreviewed(); // shared board only; never added to the counts below
  const open = (ledger.counts.OPEN ?? 0) + (ledger.counts.UNVERIFIED ?? 0) + (ledger.counts.IN_PROGRESS ?? 0);

  return (
    <>
      <section className="wrap hero">
        <h1>Solve maths on your own machine.</h1>
        <div className="hero__sub">
          <p>
            kogaion is an AI research lab you run yourself. It finds open math problems, or takes one you give it, then searches, computes, proves, and tries to break its own proof before it tells you anything.
          </p>
          <div>
            <p>No PhD required. One script to install, two commands to run.</p>
            <div className="hero__cta" style={{ marginTop: 20 }}>
              <a className="btn btn--solid" href="#run">Run it</a>
              <a className="btn" href="#results">What it found</a>
            </div>
          </div>
        </div>
        <Certificate />
        <div className="cert__cap mono">
          <span>Something it found: a 12 × 36 grid, 5 colours, no rectangle with four same-coloured corners. Nobody had one before.</span>
          <span className="muted"><a href={`${REPO}/tree/main/problems/rectangle-free-grid-5-coloring`}>checked by a proof assistant ↗</a></span>
        </div>

        <div className="counts" style={{ ["--n" as string]: 4 }}>
          <div className="count"><div className="count__n"><Counter value={formal} /></div><div className="count__l mono"><Glyph status="SOLVED_FORMAL" size={12} />conjecture proved, machine-checked</div></div>
          <div className="count"><div className="count__n"><Counter value={partial} /></div><div className="count__l mono"><Glyph status="PARTIAL" size={12} />new verified results</div></div>
          <div className="count"><div className="count__n"><Counter value={open} /></div><div className="count__l mono"><Glyph status="OPEN" size={12} />problems in the queue</div></div>
          <div className="count"><div className="count__n"><Counter value={installs.latest.unique_clones} /></div><div className="count__l mono"><span className="count__px" aria-hidden="true" />machines cloned it, last 14 days</div></div>
        </div>
      </section>

      <section className="wrap section" id="run">
        <div className="section__head">
          <span className="eyebrow">run it</span>
          <div><h2>Three steps.</h2></div>
        </div>
        <ol className="steps">
          <li data-reveal>
            <div className="steps__n mono">1</div>
            <div className="steps__body">
              <h3>Install</h3>
              <p>Open Claude Code anywhere and paste one sentence. It fetches the lab, builds what your machine can build, and checks it. Works on macOS, Linux and Windows. About five minutes.</p>
              <CopyBlock label="paste into claude code" code={INSTALL_AGENT} />
              <p className="muted" style={{ fontSize: 14 }}>Or install it as a plugin, then run it from anywhere:</p>
              <CopyBlock label="claude code · plugin" code={INSTALL_PLUGIN} />
              <p className="muted" style={{ fontSize: 14 }}>Prefer a shell? Same result:</p>
              <CopyBlock label="linux / macOS · terminal" code={INSTALL} />
              <CopyBlock label="windows · powershell (sets up WSL2)" code={INSTALL_WIN} />
            </div>
          </li>
          <li data-reveal>
            <div className="steps__n mono">2</div>
            <div className="steps__body">
              <h3>Open the lab</h3>
              <p>Start your coding agent inside the folder. Claude Code works today; Codex and others are coming.</p>
              <CopyBlock label="terminal" code={`cd ~/kogaion\nclaude`} />
            </div>
          </li>
          <li data-reveal>
            <div className="steps__n mono">3</div>
            <div className="steps__body">
              <h3>Point it at a problem</h3>
              <p>Let it hunt for open problems on its own, or hand it a conjecture.</p>
              <CopyBlock label="inside the agent" code={`/hunt\n/attack "Every even number greater than 2 is the sum of two primes."`} />
              <p className="muted" style={{ fontSize: 14 }}>Installed as a plugin? The same commands are <code>/kogaion:hunt</code> and <code>/kogaion:attack</code>, from any directory.</p>
            </div>
          </li>
        </ol>
        <p className="after">
          <strong>What it costs.</strong> The agents run on Claude Opus by default. One solving round on one problem is on the order of 1.5 million tokens, and most problems are capped at two rounds; verification adds more. Expect a real API bill if you leave <code>/hunt</code> running. The <code>model:</code> line in each agent file is the knob.
        </p>
        <p className="after muted">
          Optional: <code>./setup.sh --lean</code> adds the Lean proof assistant so results can be machine-checked. Runs on an ordinary machine; the results below came from a 16-core desktop with 7 GB of RAM.
        </p>
      </section>

      <section className="wrap section" id="results">
        <div className="section__head">
          <span className="eyebrow">what it found</span>
          <div>
            <h2>Real results on real open problems.</h2>
            <p className="lede" style={{ marginTop: 12 }}>A full square is a complete proof checked by a computer. A half square is a new, verified result that answers part of the question.</p>
          </div>
        </div>
        <ul className="found">
          {res.map((p) => (
            <li key={p.slug} data-reveal>
              <span className="tbl__status"><Glyph status={p.status} size={12} />{STATUS_LABEL[p.status]}</span>
              <div>
                <div className="found__head">
                  <Sigil journey={p.journey} status={p.status} size={28} />
                  <Link className="found__title" href={`/p/${p.slug}/`}>{humanTitle(p)}</Link>
                </div>
                <p className="found__blurb">{BLURBS[p.slug] ?? firstSentence(p.result_summary)}</p>
                <p className="found__links mono">
                  {p.writeup_pdf && <a href={`${REPO}/blob/main/problems/${p.slug}/writeup.pdf`} rel="noopener">write-up (PDF) ↗</a>}
                  <a href={`${REPO}/tree/main/problems/${p.slug}`} rel="noopener">files ↗</a>
                </p>
                <SharedLine p={p} />
              </div>
              <Link className="found__arrow" href={`/p/${p.slug}/`} aria-label={`Open ${humanTitle(p)}`}>→</Link>
            </li>
          ))}
        </ul>
        <p className="after muted">
          {ledger.problems.length} problems tracked as of {fmtDate(ledger.generated)}, including the ones it failed on. <Link href="/ledger/">Full ledger →</Link> <SharedBadge />
        </p>
      </section>

      {pending.length > 0 && (
        <section className="wrap section" id="submitted">
          <div className="section__head">
            <span className="eyebrow">submitted, not yet reviewed</span>
            <div>
              <h2>Claims waiting for the three gates.</h2>
              <p className="lede" style={{ marginTop: 12 }}>Nothing here is a result yet. Each row is a submission being rebuilt and reviewed; it moves up only when the build, the statement-fidelity review and the novelty review all pass.</p>
            </div>
          </div>
          <div className="sub__scroll" role="region" aria-label="Submitted, not yet reviewed" tabIndex={0}>
            <table className="sub">
              <thead>
                <tr><th scope="col">problem</th><th scope="col">source</th><th scope="col">kind</th><th scope="col">claimed</th><th scope="col">submitted</th><th scope="col">build</th><th scope="col">fidelity</th><th scope="col">novelty</th><th scope="col">archive</th></tr>
              </thead>
              <tbody>
                {pending.map((s) => {
                  const p = sharedProblemById(s.problem_id);
                  const src = safeUrl(p?.source_url);
                  const pr = safeUrl(s.archive_pr);
                  return (
                    <tr key={s.id}>
                      <td>{p?.title ?? s.problem_id.slice(0, 8)}</td>
                      <td className="mono">{src ? <a href={src} rel="noopener nofollow">{p?.source_key ?? "source ↗"}</a> : (p?.source_key ?? "—")}</td>
                      <td className="mono">{s.kind}</td>
                      <td className="mono">{s.claimed_status.toLowerCase()}</td>
                      <td className="mono">{fmtDate(s.created_at)}</td>
                      <td className="mono">{gateText(s.gates.build)}</td>
                      <td className="mono">{gateText(s.gates.fidelity)}</td>
                      <td className="mono">{gateText(s.gates.novelty)}</td>
                      <td className="mono">{pr ? <a href={pr} rel="noopener">pull request ↗</a> : "—"}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
          <p className="after muted">The problem title and source are shown as the lab that first registered the problem entered them; the submitter’s own summary is not shown. These rows are not counted anywhere on this page.</p>
        </section>
      )}

      <section className="wrap section" id="how">
        <div className="section__head">
          <span className="eyebrow">how it works</span>
          <div><h2>It checks itself before it talks to you.</h2></div>
        </div>
        <ol className="how">
          <li data-reveal><span className="how__px" aria-hidden="true" /><h3>Find</h3><p>Scans open-problem lists, then checks the literature to make sure the problem is really still open.</p></li>
          <li data-reveal><span className="how__px" aria-hidden="true" /><h3>Attack</h3><p>Several solvers try different strategies in parallel while another agent runs computations and hunts for counterexamples.</p></li>
          <li data-reveal><span className="how__px" aria-hidden="true" /><h3>Try to break it</h3><p>Three independent reviewers are told the proof is wrong and asked to find the mistake. All three have to fail.</p></li>
          <li data-reveal><span className="how__px" aria-hidden="true" /><h3>Machine-check</h3><p>Where possible the proof is rewritten in Lean, a proof assistant that accepts nothing it cannot verify.</p></li>
        </ol>
        <div className="promise" data-reveal>
          <p><strong>It will not pretend.</strong> A result is only called “proved” when it is machine-checked. Anything less is labelled exactly what it is. Failures stay in the ledger forever.</p>
          <p className="muted">Every result still needs a human expert to read it before it is announced. The lab's job is to make that easy: statement, proof, code, reviews and certificates are all in one folder.</p>
        </div>
      </section>
    </>
  );
}
