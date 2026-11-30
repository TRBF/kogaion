import Certificate from "@/components/Certificate";
import Counter from "@/components/Counter";
import Glyph from "@/components/Glyph";
import Pipeline from "@/components/Pipeline";
import CopyBlock from "@/components/CopyBlock";
import {
  ledger, ORDER, REPO, STATUS_LABEL, results, queue, firstSentence, shortVerification, humanTitle, fmtDate,
} from "@/lib/data";

const INSTALL = `git clone https://github.com/TRBF/kogaion && cd kogaion
./setup.sh            # core: Python venv + cadical, kissat, drat-trim, nauty   (~5 min)
./setup.sh --check    # which tiers are present → tools/manifest.json
claude                # open Claude Code in the repo`;

const OPTIONAL = `./setup.sh --lean     # Lean 4 + Mathlib, for formal proofs              (~8 GB, ~15 min)
./setup.sh --gap      # GAP 4.16 with packages, for group theory           (~1.7 GB, ~10 min)
./setup.sh --all      # everything`;

export default function Home() {
  const res = results();
  const q = queue(10);
  const counts = ORDER.filter((s) => ledger.counts[s]).map((s) => ({ s, n: ledger.counts[s] }));
  const formal = ledger.counts.SOLVED_FORMAL ?? 0;
  const partial = ledger.counts.PARTIAL ?? 0;

  return (
    <>
      <section className="wrap hero">
        <h1>A math lab that refuses to lie about what it proved.</h1>
        <div className="hero__sub">
          <p>
            kogaion is an autonomous research operation that runs inside Claude Code. It finds genuine open problems, checks that they are still open, attacks them with parallel solver and computation agents, and will not call anything solved until the claim survives three adversarial reviewers and, wherever possible, Lean 4.
          </p>
          <div>
            <p>
              So far: {formal} statement{formal === 1 ? "" : "s"} proved and kernel-checked, {partial} verified partial results, and a ledger that keeps every failure. Clone it, run one script, and point it at your own conjecture.
            </p>
            <div className="hero__cta" style={{ marginTop: 20 }}>
              <a className="btn btn--solid" href="#run">Run it</a>
              <a className="btn" href="#results">See the results</a>
            </div>
          </div>
        </div>
        <Certificate />
        <div className="cert__cap mono">
          <span>12 × 36 grid, 5 colours, no monochromatic rectangle. Found 2026-11-27, previously open.</span>
          <span className="muted">Kernel-checked in Lean 4 + Mathlib · <a href={`${REPO}/tree/main/problems/rectangle-free-grid-5-coloring`}>certificate ↗</a></span>
        </div>

        <div className="counts" style={{ ["--n" as string]: Math.min(counts.length, 10) }}>
          {counts.map(({ s, n }) => (
            <div className="count" key={s}>
              <div className="count__n"><Counter value={n} /></div>
              <div className="count__l mono"><Glyph status={s} size={12} />{STATUS_LABEL[s] ?? s.toLowerCase()}</div>
            </div>
          ))}
        </div>
      </section>

      <section className="wrap section" id="results">
        <div className="section__head">
          <span className="eyebrow">results</span>
          <div>
            <h2>What the ledger will stand behind.</h2>
            <p className="lede" style={{ marginTop: 12 }}>
              A full square is a complete, formally checked proof. A half square is a verified result weaker than the original statement: a finite range, a special case, a bound. Everything here passed statement-fidelity, a novelty re-check and three independent adversarial reviews.
            </p>
          </div>
        </div>
        <table className="tbl">
          <thead>
            <tr><th>status</th><th>problem</th><th>result</th><th>verification</th><th></th></tr>
          </thead>
          <tbody>
            {res.map((p) => (
              <tr key={p.slug} data-reveal>
                <td><span className="tbl__status"><Glyph status={p.status} size={12} />{STATUS_LABEL[p.status]}</span></td>
                <td className="tbl__prob"><a href={`/p/${p.slug}/`}>{humanTitle(p)}</a><span className="mono muted">{p.source_short}</span></td>
                <td className="tbl__res">{firstSentence(p.result_summary)}</td>
                <td className="tbl__ver">{shortVerification(p.verification_level)}</td>
                <td className="tbl__arrow"><a href={`/p/${p.slug}/`} aria-label={`Open ${humanTitle(p)}`}>→</a></td>
              </tr>
            ))}
          </tbody>
        </table>

        <div className="section__head" style={{ marginTop: 64 }}>
          <span className="eyebrow">queue</span>
          <div>
            <h2>In the queue, ranked by notability × tractability.</h2>
          </div>
        </div>
        <table className="tbl">
          <thead>
            <tr><th>status</th><th>problem</th><th>N</th><th>T</th><th>source</th><th></th></tr>
          </thead>
          <tbody>
            {q.map((p) => (
              <tr key={p.slug} data-reveal>
                <td><span className="tbl__status"><Glyph status={p.status} size={12} />{STATUS_LABEL[p.status]}</span></td>
                <td className="tbl__prob"><a href={`/p/${p.slug}/`}>{humanTitle(p)}</a></td>
                <td className="tbl__num">{p.N ?? ""}</td>
                <td className="tbl__num">{p.T ?? ""}</td>
                <td className="tbl__res muted">{p.source_short}</td>
                <td className="tbl__arrow"><a href={`/p/${p.slug}/`} aria-label={`Open ${humanTitle(p)}`}>→</a></td>
              </tr>
            ))}
          </tbody>
        </table>
        <p className="after muted">
          {ledger.problems.length} problems in the ledger as of {fmtDate(ledger.generated)}, including {ledger.counts.STALLED ?? 0} stalled and {ledger.counts.CANDIDATE ?? 0} unchecked candidates. Full table with notes: <a href={`${REPO}/blob/main/STATUS.md`}>STATUS.md ↗</a>
        </p>
      </section>

      <section className="wrap section" id="how">
        <div className="section__head">
          <span className="eyebrow">how it works</span>
          <div>
            <h2>Built to find the error, not the proof.</h2>
            <p className="lede" style={{ marginTop: 12 }}>
              One orchestrator session plans and keeps the ledger. It never does the mathematics. Six agent roles do, in a pipeline where verification is deliberately harder to pass than solving.
            </p>
          </div>
        </div>
        <Pipeline />

        <div className="section__head" style={{ marginTop: 64 }}>
          <span className="eyebrow">honesty rules</span>
          <div>
            <h2>The first five lines of the orchestrator prompt.</h2>
          </div>
        </div>
        <ol className="rules">
          <li data-reveal><span><strong>A false “solved” is the worst possible outcome.</strong> Far worse than solving nothing. Language-model proofs of open problems are wrong by default; every claim is treated as wrong until it survives verification.</span></li>
          <li data-reveal><span><strong>Statement drift is the #1 failure mode.</strong> The statement proved must be the original open problem: not a special case, a weaker variant, a misread quantifier, or a “for sufficiently large n” version of an “all n” claim. A special case is labelled partial.</span></li>
          <li data-reveal><span><strong>“Already known” is the #2 failure mode.</strong> Open-problem lists go stale. Check before solving and again after.</span></li>
          <li data-reveal><span><strong>Never phrase a result more strongly than its verification supports.</strong> Never delete or downgrade evidence of a failure to make the ledger look better.</span></li>
          <li data-reveal><span><strong>If unsure, the status is unverified, not solved.</strong></span></li>
        </ol>
      </section>

      <section className="wrap section" id="run">
        <div className="section__head">
          <span className="eyebrow">run it</span>
          <div>
            <h2>One script, then two commands.</h2>
            <p className="lede" style={{ marginTop: 12 }}>
              Everything the lab needs is in the repository: the orchestrator prompt, the six agent prompts, the ledger tooling and an installer. Linux first; macOS with Homebrew is best-effort. You need Python 3.12 or newer, gcc, make, git, curl, and Claude Code.
            </p>
          </div>
        </div>
        <div className="run">
          <div>
            <CopyBlock label="install · core tier" code={INSTALL} />
            <CopyBlock label="optional tiers" code={OPTIONAL} />
            <p className="req muted">
              Agents read <code>tools/manifest.json</code> and skip strategies whose tool is missing, saying so in their reports. Without the Lean tier, nothing is ever labelled formal.
            </p>
          </div>
          <div>
            <ul className="cmds">
              <li><code>/hunt</code><span>Run the autonomous loop: discover, literature-check, prioritize, solve, verify, repeat. Commits after every status change.</span></li>
              <li><code>/hunt resume</code><span>Pick up interrupted work recorded in <code>RESUME.md</code>.</span></li>
              <li><code>/attack &lt;problem&gt;</code><span>Bring your own conjecture as a statement, URL or arXiv id. Skips discovery; runs literature check, solving and the full verification gauntlet on it alone.</span></li>
              <li><code>scripts/ledger.py status</code><span>Regenerate <code>STATUS.md</code> and the data behind this site from the ledger.</span></li>
            </ul>
            <p className="req">
              <strong>What it costs.</strong> Agents run on Claude Opus by default; the <code>model:</code> line in each agent file is the knob. One solving round on one problem is on the order of 1.5M subagent tokens, and most problems are capped at two rounds. Verification is never budget-limited. The results above came from a 16-core machine with 7 GB of RAM.
            </p>
          </div>
        </div>
      </section>
    </>
  );
}
