"use client";
import { Fragment, useEffect, useState } from "react";
import Link from "next/link";
import { fmtDate } from "@/lib/data";
import { OUTCOME_LABEL, OUTCOME_MEANING, safeUrl, type Leaderboard as Data, type LeaderboardUser } from "@/lib/shared";
import { own } from "@/lib/board";

type Source = "snapshot" | "live" | "unreachable";
type Props = { initial: Data; url: string; localSlugs: string[]; localTitles: Record<string, string> };

const FETCH_TIMEOUT_MS = 20000;

function hhmm(iso: string | null): string {
  if (!iso) return "";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return "";
  return `${fmtDate(iso)} ${String(d.getUTCHours()).padStart(2, "0")}:${String(d.getUTCMinutes()).padStart(2, "0")} UTC`;
}

function ghUrl(login: string): string | null {
  return /^[A-Za-z0-9-]{1,39}$/.test(login) ? `https://github.com/${login}` : null;
}

export default function Leaderboard({ initial, url, localSlugs, localTitles }: Props) {
  const [data, setData] = useState<Data>(initial);
  const [source, setSource] = useState<Source>("snapshot");
  const [open, setOpen] = useState<number | null>(null);

  useEffect(() => {
    const ctl = new AbortController();
    const timer = setTimeout(() => ctl.abort(), FETCH_TIMEOUT_MS);
    fetch(url, { signal: ctl.signal, headers: { Accept: "application/json" } })
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(String(r.status)))))
      .then((d: Data) => {
        if (!d || !Array.isArray(d.users)) throw new Error("shape");
        setData(d); setSource("live");
      })
      .catch(() => setSource("unreachable"))
      .finally(() => clearTimeout(timer));
    return () => { ctl.abort(); clearTimeout(timer); };
  }, [url]);

  const local = new Set(localSlugs);
  // Slugs come from the shared board (other labs), so the local-title lookup is own-property only (see lib/board).
  const title = (s: { slug: string | null; title: string | null; problem_id: string }): string => {
    const t = own(localTitles, s.slug) || s.title || s.slug || s.problem_id.slice(0, 8);
    return typeof t === "string" ? t : s.problem_id.slice(0, 8);
  };

  const row = (u: LeaderboardUser) => {
    const gh = ghUrl(u.login);
    const avatar = safeUrl(u.avatar);
    const isOpen = open === u.github_id;
    const solvesId = `lb-solves-${u.github_id}`;
    return (
      <Fragment key={u.github_id}>
        <tr>
          <td className="mono num">{u.rank}</td>
          <td className="lb__user">
            {gh ? (
              <a href={gh} rel="noopener">
                {avatar && <img className="lb__avatar" src={avatar} alt="" width={24} height={24} loading="lazy" />}
                {u.login}
              </a>
            ) : (
              <span>
                {avatar && <img className="lb__avatar" src={avatar} alt="" width={24} height={24} loading="lazy" />}
                {u.login}
              </span>
            )}
            {u.labs > 1 && <span className="mono muted" title="labs registered under this GitHub account"> · {u.labs} labs</span>}
          </td>
          <td className="mono num">{u.formal}</td>
          <td className="mono num">{u.partial}</td>
          <td className="mono num">{u.reproof}</td>
          <td className="mono num">{u.known}</td>
          <td className="mono">{fmtDate(u.last_accepted_at)}</td>
          <td>
            <button type="button" className="chip mono" aria-expanded={isOpen} aria-controls={solvesId} onClick={() => setOpen(isOpen ? null : u.github_id)}>
              {isOpen ? "hide" : `${u.solves.length} solved`}
            </button>
          </td>
        </tr>
        {isOpen && (
          <tr id={solvesId} className="lb__solves">
            <td colSpan={8}>
              <ul className="lb__list">
                {u.solves.map((s) => {
                  const src = safeUrl(s.source_url);
                  const pr = safeUrl(s.archive_pr);
                  const here = s.slug && local.has(s.slug);
                  return (
                    <li key={s.submission_id}>
                      <span className="chip mono" title={OUTCOME_MEANING[s.outcome]}>{OUTCOME_LABEL[s.outcome] ?? s.outcome}</span>
                      {here ? <Link href={`/p/${s.slug}/`}>{title(s)}</Link> : src ? <a href={src} rel="noopener nofollow">{title(s)}</a> : <span>{title(s)}</span>}
                      <span className="mono muted">{fmtDate(s.accepted_at)}</span>
                      {pr && <a className="mono" href={pr} rel="noopener">pull request ↗</a>}
                      {s.self_posted && <span className="mono muted" title="this user registered the problem too">own problem</span>}
                    </li>
                  );
                })}
              </ul>
            </td>
          </tr>
        )}
      </Fragment>
    );
  };

  return (
    <div className="board">
      <p className="board__state mono muted">
        {source === "live" && <><span className="badge mono">live</span> fetched from the API {hhmm(data.fetched_at)}</>}
        {source === "snapshot" && <><span className="badge mono">snapshot</span> as of {hhmm(data.fetched_at) || "an unknown time"}; fetching the live board…</>}
        {source === "unreachable" && <><span className="badge badge--warn mono">snapshot</span> as of {hhmm(data.fetched_at) || "an unknown time"}; the live board could not be reached</>}
      </p>
      <div className="sub__scroll" role="region" aria-label="Leaderboard" tabIndex={0}>
        <table className="sub board__tbl">
          <thead>
            <tr>
              <th scope="col" className="num">#</th><th scope="col">GitHub user</th>
              <th scope="col" className="num" title={OUTCOME_MEANING.formal}>formal</th>
              <th scope="col" className="num" title={OUTCOME_MEANING.partial}>partial</th>
              <th scope="col" className="num" title={OUTCOME_MEANING.reproof}>reproof</th>
              <th scope="col" className="num" title={OUTCOME_MEANING.known}>known</th>
              <th scope="col">last solve</th><th scope="col">problems</th>
            </tr>
          </thead>
          <tbody>
            {data.users.map(row)}
            {data.users.length === 0 && <tr><td colSpan={8} className="muted">Nobody has an accepted solve yet. Register a lab with your GitHub account and submit a Lean proof.</td></tr>}
          </tbody>
        </table>
      </div>
    </div>
  );
}
