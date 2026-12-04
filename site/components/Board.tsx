"use client";
import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import Glyph from "@/components/Glyph";
import Sigil from "@/components/Sigil";
import { fmtDate } from "@/lib/labels";
import type { Journey } from "@/lib/sigil";
import { SHARED_STATUS_LABEL, SHARED_STATUS_MEANING, SHARED_STATUS_ORDER, ageDays, gateText, safeUrl, type Shared, type SharedProblem } from "@/lib/shared";

type Source = "snapshot" | "live" | "unreachable";
type Props = { initial: Shared; boardUrl: string; localSlugs: string[]; localTitles: Record<string, string>; localJourneys: Record<string, { journey: Journey; status: string }> };

const FETCH_TIMEOUT_MS = 20000;

function rank(s: string): number {
  const i = SHARED_STATUS_ORDER.indexOf(s);
  return i < 0 ? SHARED_STATUS_ORDER.length : i;
}

function prio(p: SharedProblem): number {
  return (p.assessment?.N ?? 0) * (p.assessment?.T ?? 0);
}

function hhmm(iso: string | null): string {
  if (!iso) return "";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return "";
  return `${fmtDate(iso)} ${String(d.getUTCHours()).padStart(2, "0")}:${String(d.getUTCMinutes()).padStart(2, "0")} UTC`;
}

export default function Board({ initial, boardUrl, localSlugs, localTitles, localJourneys }: Props) {
  const [data, setData] = useState<Shared>(initial);
  const [source, setSource] = useState<Source>("snapshot");
  const [status, setStatus] = useState<string | null>(null);
  const [q, setQ] = useState("");

  useEffect(() => {
    const ctl = new AbortController();
    const timer = setTimeout(() => ctl.abort(), FETCH_TIMEOUT_MS);
    fetch(boardUrl, { signal: ctl.signal, headers: { Accept: "application/json" } })
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(String(r.status)))))
      .then((d: Shared) => {
        if (!d || !Array.isArray(d.problems) || !Array.isArray(d.submissions)) throw new Error("shape");
        setData(d); setSource("live");
      })
      .catch(() => setSource("unreachable"))
      .finally(() => clearTimeout(timer));
    return () => { ctl.abort(); clearTimeout(timer); };
  }, [boardUrl]);

  const local = useMemo(() => new Set(localSlugs), [localSlugs]);
  const byId = useMemo(() => new Map(data.problems.map((p) => [p.id, p])), [data]);

  const counts = useMemo(() => {
    const c: Record<string, number> = {};
    for (const p of data.problems) c[p.status] = (c[p.status] ?? 0) + 1;
    return c;
  }, [data]);
  const statuses = useMemo(
    () => Object.keys(counts).sort((a, b) => rank(a) - rank(b) || a.localeCompare(b)),
    [counts],
  );

  const title = (p: SharedProblem) => (p.slug && localTitles[p.slug]) || p.title || p.slug || p.id.slice(0, 8);

  const rows = useMemo(() => {
    const needle = q.trim().toLowerCase();
    return data.problems
      .filter((p) => !status || p.status === status)
      .filter((p) => {
        if (!needle) return true;
        const hay = [title(p), p.slug, p.source_key, p.status, SHARED_STATUS_LABEL[p.status], p.accepted?.lab, ...p.claims.map((c) => c.lab)]
          .filter(Boolean).join(" ").toLowerCase();
        return hay.includes(needle);
      })
      .sort((a, b) => rank(a.status) - rank(b.status) || prio(b) - prio(a) || (a.slug ?? "").localeCompare(b.slug ?? ""));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [data, status, q, localTitles]);

  const subs = data.submissions;

  return (
    <div className="board">
      <p className="board__state mono muted">
        {source === "live" && <><span className="badge mono">live</span> fetched from the API {hhmm(data.fetched_at)}</>}
        {source === "snapshot" && <><span className="badge mono">snapshot</span> as of {hhmm(data.fetched_at) || "an unknown time"}; fetching the live board…</>}
        {source === "unreachable" && <><span className="badge badge--warn mono">snapshot</span> as of {hhmm(data.fetched_at) || "an unknown time"}; the live board could not be reached</>}
      </p>

      <div className="counts counts--board" style={{ ["--n" as string]: Math.max(2, statuses.length) }}>
        {statuses.map((s) => (
          <button key={s} type="button" className={`count count--btn${status === s ? " is-on" : ""}`} onClick={() => setStatus(status === s ? null : s)}
                  aria-pressed={status === s} title={SHARED_STATUS_MEANING[s] ?? s}>
            <span className="count__n">{counts[s]}</span>
            <span className="count__l mono"><Glyph status={s} size={12} />{SHARED_STATUS_LABEL[s] ?? s.toLowerCase()}</span>
          </button>
        ))}
      </div>

      <div className="board__bar">
        <div className="chips" role="group" aria-label="Filter by status">
          <button type="button" className={`chip mono${status === null ? " is-on" : ""}`} aria-pressed={status === null} onClick={() => setStatus(null)}>all · {data.problems.length}</button>
          {statuses.map((s) => (
            <button key={s} type="button" className={`chip mono${status === s ? " is-on" : ""}`} aria-pressed={status === s} onClick={() => setStatus(status === s ? null : s)}>
              {SHARED_STATUS_LABEL[s] ?? s.toLowerCase()} · {counts[s]}
            </button>
          ))}
        </div>
        <input className="search mono" type="search" value={q} onChange={(e) => setQ(e.target.value)} placeholder="search title, source, lab" aria-label="Search the board" />
      </div>

      {status && <p className="meaning">{SHARED_STATUS_MEANING[status] ?? ""}</p>}

      <div className="sub__scroll" role="region" aria-label="Problems on the shared board" tabIndex={0}>
        <table className="sub board__tbl">
          <thead>
            <tr><th scope="col">status</th><th scope="col">problem</th><th scope="col">source</th><th scope="col" className="num">N</th><th scope="col" className="num">T</th><th scope="col">claims</th><th scope="col">accepted</th></tr>
          </thead>
          <tbody>
            {rows.map((p) => {
              const src = safeUrl(p.source_url);
              const here = p.slug && local.has(p.slug);
              return (
                <tr key={p.id}>
                  <td><span className="tbl__status"><Glyph status={p.status} size={12} />{SHARED_STATUS_LABEL[p.status] ?? p.status.toLowerCase()}</span></td>
                  <td className="board__prob">
                    {here && p.slug && localJourneys[p.slug] && <Sigil journey={localJourneys[p.slug].journey} status={localJourneys[p.slug].status} size={22} />}
                    {here ? <Link href={`/p/${p.slug}/`}>{title(p)}</Link> : <span>{title(p)}</span>}
                    {p.slug && title(p) !== p.slug && <span className="mono muted">{p.slug}</span>}
                  </td>
                  <td className="mono">{src ? <a href={src} rel="noopener nofollow">{p.source_key ?? "source ↗"}</a> : (p.source_key ?? "—")}</td>
                  <td className="mono num">{p.assessment?.N ?? "—"}</td>
                  <td className="mono num">{p.assessment?.T ?? "—"}</td>
                  <td className="mono">{p.claims.length ? p.claims.map((c) => `${c.lab} (${ageDays(c.since)} d)`).join(", ") : "—"}</td>
                  <td className="mono">{p.accepted ? `${p.accepted.lab}${p.accepted.flags.length ? ` [${p.accepted.flags.join(", ")}]` : ""}` : "—"}</td>
                </tr>
              );
            })}
            {rows.length === 0 && <tr><td colSpan={7} className="muted">Nothing matches.</td></tr>}
          </tbody>
        </table>
      </div>

      <h2 className="board__h2">Submissions</h2>
      <p className="lede board__lede">Every result a lab has sent in. A row counts for nothing until the build, the statement-fidelity review and the novelty review all pass; then the problem above changes status.</p>
      <div className="sub__scroll" role="region" aria-label="Submissions" tabIndex={0}>
        <table className="sub">
          <thead>
            <tr><th scope="col">problem</th><th scope="col">lab</th><th scope="col">kind</th><th scope="col">claimed</th><th scope="col">submitted</th><th scope="col">build</th><th scope="col">fidelity</th><th scope="col">novelty</th><th scope="col">accepted</th><th scope="col">archive</th></tr>
          </thead>
          <tbody>
            {subs.map((s) => {
              const p = byId.get(s.problem_id);
              const pr = safeUrl(s.archive_pr);
              return (
                <tr key={s.id}>
                  <td>{p ? (p.slug && local.has(p.slug) ? <Link href={`/p/${p.slug}/`}>{title(p)}</Link> : title(p)) : s.problem_id.slice(0, 8)}</td>
                  <td className="mono">{s.lab}</td>
                  <td className="mono">{s.kind}</td>
                  <td className="mono">{s.claimed_status.toLowerCase()}</td>
                  <td className="mono">{fmtDate(s.created_at)}</td>
                  <td className="mono">{gateText(s.gates.build)}</td>
                  <td className="mono">{gateText(s.gates.fidelity)}</td>
                  <td className="mono">{gateText(s.gates.novelty)}</td>
                  <td className="mono">{s.accepted_at ? fmtDate(s.accepted_at) : "—"}</td>
                  <td className="mono">{pr ? <a href={pr} rel="noopener">pull request ↗</a> : "—"}</td>
                </tr>
              );
            })}
            {subs.length === 0 && <tr><td colSpan={10} className="muted">No submissions yet.</td></tr>}
          </tbody>
        </table>
      </div>
    </div>
  );
}
