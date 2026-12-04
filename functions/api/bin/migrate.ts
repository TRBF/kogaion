// Apply the schema to DATABASE_URL and exit (the server does this on start too; this is for tests and operators).
//   DATABASE_URL=postgresql://... node functions/api/bin/migrate.ts
import { Db, databaseUrl } from "../db.ts";

const db = new Db(databaseUrl(), 1);
await db.migrate();
await db.end();
console.log("schema applied");
