// The shared ledger schema. Idempotent (CREATE ... IF NOT EXISTS / CREATE OR REPLACE VIEW), applied by the API under an
// advisory lock (db.ts) on the first start after this text changed; schema_applied holds its sha256. Edit here; `node functions/api/bin/schema.ts` prints it for psql.
export const SCHEMA_SQL = String.raw`
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE IF NOT EXISTS schema_applied (
  id int PRIMARY KEY DEFAULT 1 CHECK (id = 1), sha256 text NOT NULL, at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS labs (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  name text NOT NULL CHECK (length(name) <= 40),
  key_hash text UNIQUE NOT NULL,
  role text NOT NULL DEFAULT 'lab' CHECK (role IN ('lab','maintainer','worker')),
  created_at timestamptz NOT NULL DEFAULT now(),
  disabled_at timestamptz,
  licence_accepted_at timestamptz NOT NULL,
  reg_ip inet
);
CREATE TABLE IF NOT EXISTS problems (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  canonical_slug text NOT NULL,
  source_key text UNIQUE CHECK (source_key ~ '^(erdos|kourovka|arxiv|mo|oeis|wiki|other):[A-Za-z0-9._#/-]{1,120}$'),
  title text NOT NULL,
  statement_verbatim text NOT NULL,
  source_citation text NOT NULL,
  source_url text,
  created_by uuid REFERENCES labs(id),
  created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS problems_title_trgm ON problems USING gin (title gin_trgm_ops);
CREATE INDEX IF NOT EXISTS problems_stmt_trgm ON problems USING gin (left(statement_verbatim,300) gin_trgm_ops);
CREATE TABLE IF NOT EXISTS aliases (
  lab_id uuid REFERENCES labs(id), local_slug text NOT NULL, problem_id uuid REFERENCES problems(id),
  PRIMARY KEY (lab_id, local_slug)
);
CREATE TABLE IF NOT EXISTS assessments (
  problem_id uuid REFERENCES problems(id), lab_id uuid REFERENCES labs(id),
  n real, t real, lit_verdict text, local_status text, lit_check_sha text,
  at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (problem_id, lab_id)
);
CREATE TABLE IF NOT EXISTS claims (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  problem_id uuid REFERENCES problems(id) NOT NULL, lab_id uuid REFERENCES labs(id) NOT NULL,
  started_at timestamptz NOT NULL DEFAULT now(), last_round_at timestamptz NOT NULL DEFAULT now(),
  released_at timestamptz
);
CREATE TABLE IF NOT EXISTS events (
  id uuid PRIMARY KEY,
  problem_id uuid REFERENCES problems(id) NOT NULL, lab_id uuid REFERENCES labs(id) NOT NULL,
  kind text NOT NULL CHECK (kind IN ('round_done','lemma','compute_range','stalled','note')),
  text text NOT NULL CHECK (length(text) <= 4096),
  payload jsonb CHECK (pg_column_size(payload) <= 16384),
  client_time timestamptz, received_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS submissions (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  problem_id uuid REFERENCES problems(id) NOT NULL, lab_id uuid REFERENCES labs(id) NOT NULL,
  kind text NOT NULL CHECK (kind IN ('lean','informal')),
  claimed_status text NOT NULL, summary text CHECK (length(summary) <= 2000),
  manifest jsonb NOT NULL, payload bytea, payload_sha256 text, payload_bytes int, payload_deleted_at timestamptz,
  lease_until timestamptz, lease_count int NOT NULL DEFAULT 0,
  worker_state text NOT NULL DEFAULT 'queued' CHECK (worker_state IN ('queued','building','done','dead')),
  build_verdict text, toolchain text, checked_statement text, axioms jsonb, build_log text,
  fidelity_verdict text CHECK (fidelity_verdict IN ('pass','partial','fail')), fidelity_report text, fidelity_at timestamptz,
  novelty_verdict text CHECK (novelty_verdict IN ('new','independent_reproof','known')), novelty_citation text, novelty_report text, novelty_at timestamptz,
  accepted_at timestamptz, archive_pr text,
  created_at timestamptz NOT NULL DEFAULT now()
);
ALTER TABLE submissions ADD COLUMN IF NOT EXISTS lease_token uuid;
ALTER TABLE submissions ADD COLUMN IF NOT EXISTS archive_state text CHECK (archive_state IN ('pending','opening','opened','failed'));
ALTER TABLE submissions ADD COLUMN IF NOT EXISTS archive_attempts int NOT NULL DEFAULT 0;
ALTER TABLE submissions ADD COLUMN IF NOT EXISTS archive_error text;
ALTER TABLE submissions ADD COLUMN IF NOT EXISTS archive_at timestamptz;
-- verified GitHub identity (device flow at registration or POST /labs/github/link); null for unlinked labs
ALTER TABLE labs ADD COLUMN IF NOT EXISTS github_id bigint;
ALTER TABLE labs ADD COLUMN IF NOT EXISTS github_login text;
ALTER TABLE labs ADD COLUMN IF NOT EXISTS github_avatar text;
ALTER TABLE labs ADD COLUMN IF NOT EXISTS github_linked_at timestamptz;
CREATE INDEX IF NOT EXISTS labs_github_id_idx ON labs (github_id);
-- the shared candidate pool (issue #15): true until a lab reports the problem open or claims it
ALTER TABLE problems ADD COLUMN IF NOT EXISTS candidate boolean NOT NULL DEFAULT false;
-- what a negative lit-check verdict rests on (URL or reference)
ALTER TABLE assessments ADD COLUMN IF NOT EXISTS citation text;
CREATE TABLE IF NOT EXISTS source_coverage (
  source text NOT NULL, lab_id uuid REFERENCES labs(id) NOT NULL, scanned_through text NOT NULL,
  at timestamptz NOT NULL DEFAULT now(), PRIMARY KEY (source, lab_id)
);
ALTER TABLE submissions DROP CONSTRAINT IF EXISTS submissions_build_verdict_check;
-- rows from before the fail:<reason> vocabulary would make the re-added CHECK abort the whole migration
UPDATE submissions SET build_verdict='fail:build' WHERE build_verdict='fail';
ALTER TABLE submissions ADD CONSTRAINT submissions_build_verdict_check
  CHECK (build_verdict IS NULL OR build_verdict = 'pass'
         OR build_verdict ~ '^fail:(build|checker|missing_theorem|axioms|timeout|oom|payload)$');
CREATE INDEX IF NOT EXISTS claims_problem_idx ON claims (problem_id);
CREATE INDEX IF NOT EXISTS claims_lab_idx ON claims (lab_id);
CREATE INDEX IF NOT EXISTS events_problem_received_idx ON events (problem_id, received_at DESC);
CREATE INDEX IF NOT EXISTS submissions_problem_idx ON submissions (problem_id);
CREATE INDEX IF NOT EXISTS submissions_queue_idx ON submissions (worker_state, created_at);
CREATE TABLE IF NOT EXISTS budgets (lab_id uuid REFERENCES labs(id), day date NOT NULL, writes int NOT NULL DEFAULT 0, submissions int NOT NULL DEFAULT 0, PRIMARY KEY (lab_id, day));
ALTER TABLE budgets ADD COLUMN IF NOT EXISTS candidates int NOT NULL DEFAULT 0;
CREATE TABLE IF NOT EXISTS reg_budget (ip inet NOT NULL, day date NOT NULL, n int NOT NULL DEFAULT 0, PRIMARY KEY (ip, day));
CREATE TABLE IF NOT EXISTS worker_heartbeat (id int PRIMARY KEY DEFAULT 1, lean text, mathlib_rev text, seen_at timestamptz NOT NULL DEFAULT now());

CREATE OR REPLACE VIEW live_claims AS
  SELECT * FROM claims WHERE released_at IS NULL AND last_round_at > now() - interval '72 hours';

CREATE OR REPLACE VIEW problem_status AS
SELECT p.id AS problem_id,
  COALESCE(
    (SELECT CASE WHEN s.novelty_verdict='known' THEN 'KNOWN_RESULT'
                 WHEN s.fidelity_verdict='partial' THEN 'PARTIAL'
                 ELSE 'SOLVED_FORMAL' END
       FROM submissions s WHERE s.problem_id=p.id AND s.accepted_at IS NOT NULL AND s.kind='lean'
       ORDER BY s.accepted_at DESC LIMIT 1),
    (SELECT CASE a.lit_verdict WHEN 'known' THEN 'KNOWN_RESULT' WHEN 'already_solved' THEN 'ALREADY_SOLVED' END
       FROM assessments a JOIN labs l ON l.id=a.lab_id
       WHERE a.problem_id=p.id AND l.role='maintainer' AND a.lit_verdict IN ('known','already_solved') LIMIT 1),
    (SELECT 'UNVERIFIED_EXTERNAL' FROM submissions s WHERE s.problem_id=p.id AND s.accepted_at IS NULL
       AND s.worker_state <> 'dead' AND COALESCE(s.build_verdict,'') NOT LIKE 'fail%' AND COALESCE(s.fidelity_verdict,'') <> 'fail' LIMIT 1),
    (SELECT 'CLAIMED' FROM live_claims c WHERE c.problem_id=p.id LIMIT 1),
    (SELECT 'STALLED' FROM events e WHERE e.problem_id=p.id AND e.kind='stalled'
       AND NOT EXISTS (SELECT 1 FROM claims c WHERE c.problem_id=p.id AND c.started_at > e.received_at)
       ORDER BY e.received_at DESC LIMIT 1),
    CASE WHEN p.candidate THEN 'CANDIDATE' ELSE 'OPEN' END) AS status
FROM problems p;
`;
