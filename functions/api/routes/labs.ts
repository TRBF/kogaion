import { Hono } from "hono";
import { isIP } from "node:net";
import type { Context } from "hono";
import { chargeRegistration, me, newKey, requireRole } from "../auth.ts";
import type { Env } from "../auth.ts";
import type { Db } from "../db.ts";
import { ApiError } from "../errors.ts";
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

const Register = z.object({ name: z.string().min(1).max(40), accept_licence: z.boolean().default(false) });

export function labsRoutes(db: Db, peerIp?: PeerIp): Hono<Env> {
  const r = new Hono<Env>();

  r.post("/labs", async (c) => {
    const body = await jsonBody(c, Register);
    if (!body.accept_licence) throw new ApiError(400, "licence_required", "set accept_licence=true to register");
    const ip = clientIp(c, peerIp);
    await chargeRegistration(db, ip);
    const { key, hash } = newKey();
    const row = await db.one("INSERT INTO labs(name,key_hash,role,licence_accepted_at,reg_ip) VALUES ($1,$2,'lab',now(),$3) RETURNING id", [body.name, hash, ip]);
    return c.json({ lab_id: String(row!.id), key }, 201);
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

  return r;
}
