// Neon branch policy for the kogaion shared ledger (docs/OPS.md). Applied with `neon deploy`.
//
//   api   functions/api    the shared-ledger API, served at api.kogaion-lab.com (custom domain, default branch only)
//   cron  functions/cron   dispatches the repository's scheduled workflows (GitHub's own schedules never fire here)
//
// Secrets are never in this file. They are set once per function with
//   neon functions deploy <slug> --src functions/<slug>/index.ts --env KEY=VALUE
// and `onUndefined: "skip"` below makes `neon deploy` leave them in place. Keys the functions read:
//   api:  GITHUB_APP_ID, GITHUB_APP_PRIVATE_KEY      archive bot (optional: without them accepted results stay on the board only)
//   cron: GITHUB_DISPATCH_TOKEN (fine-grained PAT, Actions: read and write) or the same GitHub App credentials with the
//         Actions permission added
import { defineConfig } from "@neon/config/v1";

const GITHUB_REPO = "TRBF/kogaion";
const secret = (name: string) => ({ value: process.env[name], required: false as const, onUndefined: "skip" as const });

export default defineConfig({
  functions: {
    api: {
      name: "kogaion shared ledger API",
      source: "./functions/api/index.ts",
      customDomains: ["api.kogaion-lab.com"],
      env: {
        GITHUB_REPO,
        GITHUB_APP_ID: secret("GITHUB_APP_ID"),
        GITHUB_APP_PRIVATE_KEY: secret("GITHUB_APP_PRIVATE_KEY"),
      },
    },
    cron: {
      name: "kogaion schedule dispatcher",
      source: "./functions/cron/index.ts",
      env: {
        GITHUB_REPO,
        GITHUB_DISPATCH_TOKEN: secret("GITHUB_DISPATCH_TOKEN"),
        GITHUB_APP_ID: secret("GITHUB_APP_ID"),
        GITHUB_APP_PRIVATE_KEY: secret("GITHUB_APP_PRIVATE_KEY"),
      },
    },
  },
  // One trigger per scheduled workflow, on the minutes its own `cron:` names (tests/test_neon_config.py checks).
  triggers: {
    "shared-snapshot": { type: "schedule", function: "cron", cron: "3,18,33,48 * * * *", functionPath: "/dispatch/shared-snapshot.yml" },
    "archive-merge": { type: "schedule", function: "cron", cron: "17 * * * *", functionPath: "/dispatch/archive-merge.yml" },
    "traffic": { type: "schedule", function: "cron", cron: "23 * * * *", functionPath: "/dispatch/traffic.yml" },
    "shared-health": { type: "schedule", function: "cron", cron: "23 6 * * *", functionPath: "/dispatch/shared-health.yml" },
    "review": { type: "schedule", function: "cron", cron: "41 * * * *", functionPath: "/dispatch/review.yml" },
  },
});
