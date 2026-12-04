// Print the schema SQL (for psql, diffing, or a self-hosted database you want to inspect first).
//   node functions/api/bin/schema.ts | psql "$DATABASE_URL"
import { SCHEMA_SQL } from "../schema.ts";

process.stdout.write(SCHEMA_SQL);
