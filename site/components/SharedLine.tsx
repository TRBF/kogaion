import type { Problem } from "@/lib/data";
import { sharedFor, ageDays, SHARED_STATUS_LABEL } from "@/lib/shared";

// One mono line under a result: derived shared status, live claims with ages, who the accepted result came from.
export default function SharedLine({ p }: { p: Problem }) {
  const s = sharedFor(p);
  if (!s) return null;
  const claims = s.claims.length
    ? `${s.claims.length} live claim${s.claims.length > 1 ? "s" : ""} (${s.claims.map((c) => `${c.lab}, ${ageDays(c.since)} d`).join("; ")})`
    : null;
  const flags = s.accepted?.flags.length ? ` [${s.accepted.flags.join(", ")}]` : "";
  return (
    <p className="shared mono muted">
      shared: {SHARED_STATUS_LABEL[s.status] ?? s.status.toLowerCase()}
      {claims && <> · {claims}</>}
      {s.accepted && <> · accepted from {s.accepted.lab}{flags}</>}
    </p>
  );
}
