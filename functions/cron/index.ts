// Schedule dispatcher (Neon Function, slug `cron`). GitHub never delivers `schedule` events for this repository
// (docs/OPS.md, "Schedules"), so Neon Function Triggers fire this function on each workflow's cron and it starts the
// workflow through the workflow_dispatch API. One trigger per workflow, each with its own path:
//   POST /dispatch/<workflow>.yml      body: Neon's trigger envelope
// Only calls carrying Neon's X-Neon-Trigger-Invocation-Id header are accepted (Neon strips client-set X-Neon-*
// headers), and only workflows in WORKFLOWS are dispatched. Credentials, in order of preference:
//   GITHUB_DISPATCH_TOKEN    a fine-grained PAT for the repository with the single permission "Actions: read and write"
//   GITHUB_APP_ID + GITHUB_APP_PRIVATE_KEY   the archive bot's GitHub App, if it has been given the Actions permission
// Without either, the function answers 200 with dispatched=false (not an error: Neon would retry for 72 hours).
import { parseTriggerDelivery } from "@neon/functions/triggers";
import { Hono } from "hono";
import { GitHubApp } from "../api/github.ts";

/** Workflows this function may start; tests/test_neon_config.py keeps the trigger crons in step with the workflow files. */
export const WORKFLOWS: ReadonlySet<string> = new Set(["shared-snapshot.yml", "archive-merge.yml", "traffic.yml", "shared-health.yml", "review.yml"]);

const REPO = process.env.GITHUB_REPO ?? "TRBF/kogaion";
const API = "https://api.github.com";

let appClient: GitHubApp | null | undefined;

async function token(): Promise<string | null> {
  if (process.env.GITHUB_DISPATCH_TOKEN) return process.env.GITHUB_DISPATCH_TOKEN;
  if (appClient === undefined) {
    const id = process.env.GITHUB_APP_ID, key = process.env.GITHUB_APP_PRIVATE_KEY;
    appClient = id && key ? new GitHubApp(id, key.replace(/\\n/g, "\n"), REPO) : null;
  }
  return appClient ? appClient.installationToken() : null;
}

export async function dispatch(workflow: string, ref = "main"): Promise<{ status: number; detail: string }> {
  const tok = await token();
  if (!tok) return { status: 0, detail: "no GITHUB_DISPATCH_TOKEN and no GitHub App configured" };
  const r = await fetch(`${API}/repos/${REPO}/actions/workflows/${workflow}/dispatches`, {
    method: "POST",
    headers: { Authorization: `Bearer ${tok}`, Accept: "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28",
      "User-Agent": "kogaion-cron", "Content-Type": "application/json" },
    body: JSON.stringify({ ref }),
    signal: AbortSignal.timeout(30_000),
  });
  const detail = r.status === 204 ? "dispatched" : (await r.text()).slice(0, 300);
  return { status: r.status, detail };
}

const app = new Hono();

app.get("/", (c) => c.json({ ok: true, workflows: [...WORKFLOWS], repo: REPO }));

app.post("/dispatch/:workflow", async (c) => {
  const parsed = await parseTriggerDelivery(c.req.raw);
  if (!parsed.ok) return c.json({ error: "not a trigger call", reason: parsed.error }, 401);
  const workflow = c.req.param("workflow");
  if (!WORKFLOWS.has(workflow)) return c.json({ error: "unknown workflow", workflow }, 404);
  const { status, detail } = await dispatch(workflow);
  const log = `dispatch ${workflow} (${parsed.invocation.trigger.name}, ${parsed.invocation.invocationId}): ${status} ${detail}`;
  if (status === 204) {
    console.log(log);
    return c.json({ dispatched: true, workflow });
  }
  console.warn(log);
  // GitHub 5xx or network trouble: let Neon retry. Anything else (no credentials, 401/403/404/422) is configuration,
  // and retrying for 72 hours would only repeat the same failure: answer 200 so the run is recorded and dropped.
  if (status >= 500) return c.json({ dispatched: false, workflow, status, detail }, 503, { "Retry-After": "300" });
  return c.json({ dispatched: false, workflow, status, detail });
});

export default app;
