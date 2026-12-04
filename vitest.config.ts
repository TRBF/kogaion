import { defineConfig } from "vitest/config";

export default defineConfig({
  test: {
    include: ["tests/functions/**/*.test.ts"],
    globalSetup: ["tests/functions/pg-setup.ts"],
    testTimeout: 60_000,
    hookTimeout: 120_000,
    fileParallelism: false, // one throwaway Postgres cluster, tables truncated between tests
  },
});
