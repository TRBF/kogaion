const STAGES: { name: string; who: string; what: string }[] = [
  { name: "scout", who: "scout", what: "Finds candidate problems in curated sources. Records statements verbatim." },
  { name: "lit-check", who: "lit-checker", what: "Is it still open? Exhaustive search, every query logged. Defaults to suspicion." },
  { name: "score", who: "orchestrator", what: "Notability × tractability. Famous-but-hopeless problems get one short pass." },
  { name: "compute ∥ solve", who: "computer, 3 solvers", what: "Small cases, SAT, counterexample search, and three different proof strategies in parallel." },
  { name: "critic", who: "fresh solver", what: "Names the weakest step in each attempt. No progress after two rounds: stalled." },
  { name: "fidelity", who: "verifier", what: "Is the proved statement the original statement, word for word? Special case → partial." },
  { name: "novelty", who: "lit-checker", what: "Is the method already in print? Then it is a known result, not a solution." },
  { name: "3 adversaries", who: "3 verifiers", what: "Each told the proof is wrong and asked to find the error. All three must fail." },
  { name: "formalize", who: "formalizer", what: "Lean 4 + Mathlib with zero sorry, or a DRAT certificate, or an independent reimplementation." },
  { name: "ledger", who: "orchestrator", what: "Status, write-up, STATUS.md. Failures are never deleted." },
];

export default function Pipeline() {
  return (
    <ol className="pipe" aria-label="Verification pipeline">
      {STAGES.map((s, i) => (
        <li className="pipe__stage" key={s.name} style={{ ["--i" as string]: i }} data-reveal>
          <span className="pipe__block" aria-hidden="true" />
          <div>
            <div className="pipe__name mono">{s.name}</div>
            <div className="pipe__who mono muted">{s.who}</div>
            <p className="pipe__what">{s.what}</p>
          </div>
        </li>
      ))}
    </ol>
  );
}
