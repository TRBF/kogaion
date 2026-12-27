import { Hono } from "hono";
import { isIP } from "node:net";
import type { Context } from "hono";
import { charge, chargeRegistration, me, newKey, requireRole } from "../auth.ts";
import type { Env } from "../auth.ts";
import type { Db } from "../db.ts";
import { ApiError } from "../errors.ts";
import { GitHubError } from "../github.ts";
import type { GitHubUser, GitHubUserLookup } from "../github.ts";
import { jsonBody, z } from "../validate.ts";

export type PeerIp = (c: Context<any>) => string | undefined;

/** The rightmost X-Forwarded-For hop is the one our ingress appended (the peer it saw); everything to its left is
 *  client-supplied and spoofable. Without the header, the socket peer (when the runtime exposes it). */
export function clientIp(c: Context<any>, peerIp?: PeerIp): string {
  const xff = c.req.header("x-forwarded-for");
  if (xff) {
    const hop = xff.split(",").at(-1)!.trim();
    if (isIP(hop)) return hop;
  }
  return peerIp?.(c) ?? "0.0.0.0";
}

const Register = z.object({ name: z.string().min(1).max(40), accept_licence: z.boolean().default(false), github_token: z.string().max(512).optional() });
const Link = z.object({ github_token: z.string().min(1).max(512) });

/** Resolve a device-flow token to a GitHub user, mapping GitHub's answers to API errors. The token is not logged. */
export async function lookupUser(users: GitHubUserLookup, token: string): Promise<GitHubUser> {
  try {
    return await users.user(token);
  } catch (e) {
    if (e instanceof GitHubError && e.status === 401) throw new ApiError(400, "github_token_invalid", "GitHub did not accept the token");
    console.warn(`github user lookup failed: ${e instanceof GitHubError ? `status ${e.status}` : "transport error"}`);
    throw new ApiError(502, "github_unavailable", "could not reach GitHub to verify the token", true);
  }
}

export function labsRoutes(db: Db, peerIp: PeerIp | undefined, users: GitHubUserLookup): Hono<Env> {
  const r = new Hono<Env>();

  r.post("/labs", async (c) => {
    const body = await jsonBody(c, Register);
    if (!body.accept_licence) throw new ApiError(400, "licence_required", "set accept_licence=true to register");
    if (!body.github_token) throw new ApiError(400, "github_required", "register with a GitHub device-flow token (github_token); see docs/RUNNING.md");
    const ip = clientIp(c, peerIp);
    await chargeRegistration(db, ip);                    // before the GitHub call: a flood must pay before it makes us call out
    const u = await lookupUser(users, body.github_token);
    const { key, hash } = newKey();
    const row = await db.one(`INSERT INTO labs(name,key_hash,role,licence_accepted_at,reg_ip,github_id,github_login,github_avatar,github_linked_at)
                              VALUES ($1,$2,'lab',now(),$3,$4,$5,$6,now()) RETURNING id`, [body.name, hash, ip, u.id, u.login, u.avatar_url]);
    return c.json({ lab_id: String(row!.id), key }, 201);
  });

  r.post("/labs/github/link", requireRole(db, "lab", "maintainer"), async (c) => {
    const body = await jsonBody(c, Link);
    await charge(db, me(c).id, "writes");
    const u = await lookupUser(users, body.github_token);
    await db.exec("UPDATE labs SET github_id=$1, github_login=$2, github_avatar=$3, github_linked_at=now() WHERE id=$4", [u.id, u.login, u.avatar_url, me(c).id]);
    return c.json({ lab_id: me(c).id, github_login: u.login });
  });

  r.post("/labs/rotate", requireRole(db, "lab", "maintainer", "worker"), async (c) => {
    const { key, hash } = newKey();
    await db.exec("UPDATE labs SET key_hash=$1 WHERE id=$2", [hash, me(c).id]);
    return c.json({ lab_id: me(c).id, key });
  });

  r.post("/labs/:lab_id/disable", requireRole(db, "maintainer"), async (c) => {
    const labId = c.req.param("lab_id");
    const n = await db.exec("UPDATE labs SET disabled_at=now() WHERE id=$1 AND disabled_at IS NULL", [labId]);
    if (n === 0) throw new ApiError(404, "not_found", "lab not found or already disabled");
    return c.json({ disabled: labId });
  });

  // Bulk undo for a lab that poisoned the pool: its verdicts, its coverage, and the candidates only it ever touched.
  r.post("/labs/:lab_id/revoke", requireRole(db, "maintainer"), async (c) => {
    const labId = c.req.param("lab_id");
    if (!(await db.one("SELECT 1 AS x FROM labs WHERE id=$1", [labId]))) throw new ApiError(404, "not_found", "lab");
    const n = (await db.one(`WITH a AS (DELETE FROM assessments WHERE lab_id=$1 RETURNING 1), v AS (DELETE FROM source_coverage WHERE lab_id=$1 RETURNING 1)
                             SELECT (SELECT count(*) FROM a) AS assessments, (SELECT count(*) FROM v) AS coverage`, [labId]))!;
    const own = `SELECT p.id FROM problems p WHERE p.created_by=$1 AND p.candidate
                   AND NOT EXISTS (SELECT 1 FROM aliases x WHERE x.problem_id=p.id AND x.lab_id<>$1)
                   AND NOT EXISTS (SELECT 1 FROM assessments x WHERE x.problem_id=p.id)
                   AND NOT EXISTS (SELECT 1 FROM claims x WHERE x.problem_id=p.id)
                   AND NOT EXISTS (SELECT 1 FROM events x WHERE x.problem_id=p.id)
                   AND NOT EXISTS (SELECT 1 FROM submissions x WHERE x.problem_id=p.id)`;
    const ids = (await db.all(own, [labId])).map((r) => String(r.id));
    await db.exec("DELETE FROM aliases WHERE lab_id=$1 AND problem_id = ANY($2::uuid[])", [labId, ids]);
    const candidates = await db.exec("DELETE FROM problems WHERE id = ANY($1::uuid[])", [ids]);
    return c.json({ revoked: labId, assessments: Number(n.assessments), coverage: Number(n.coverage), candidates });
  });

  return r;
}
