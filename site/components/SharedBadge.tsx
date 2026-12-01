import { boardState, sharedFetchedAt } from "@/lib/shared";
import { fmtDate } from "@/lib/data";

// "shared board stale" is the spec's wording for both a missing and an outdated snapshot (checked at build time).
export default function SharedBadge() {
  if (boardState() === "live") return <span className="badge mono">shared board as of {fmtDate(sharedFetchedAt)}</span>;
  const when = sharedFetchedAt ? `last fetched ${fmtDate(sharedFetchedAt)}; ` : "";
  return <span className="badge badge--warn mono" title={`${when}showing the local ledger only`}>shared board stale</span>;
}
