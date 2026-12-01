#!/usr/bin/env python3
"""Mint a maintainer or worker key directly in the shared-ledger database.

There is deliberately no API route for this: privileged roles are created by whoever holds the DSN.

Usage:
  scripts/mint_key.py --role maintainer|worker --name NAME [--dsn DSN]   # DSN defaults to $DATABASE_URL
  scripts/mint_key.py --rotate LAB_ID [--dsn DSN]                          # new key for an existing lab row

The key is printed once. Store it in Key Vault (deploy/70_secrets.sh), the maintainer's .kogaion/lab.toml,
or the worker's /etc/kogaion/worker.env; never in git. Standard library only; needs the `psql` binary.
"""
import argparse, base64, hashlib, os, secrets, subprocess, sys, uuid

def new_key():
    key = base64.urlsafe_b64encode(secrets.token_bytes(32)).decode().rstrip("=")
    return key, hashlib.sha256(key.encode()).hexdigest()

def psql(dsn, sql, params):
    """Run one statement with psql variables (quoted server-side), return the single output line.

    The statement is piped on stdin rather than passed via -c: psql only performs
    :'var' interpolation when reading a script (stdin or -f), not for a -c argument.
    """
    cmd = ["psql", dsn, "-X", "-q", "-A", "-t", "-v", "ON_ERROR_STOP=1"]
    for k, v in params.items():
        cmd += ["-v", f"{k}={v}"]
    r = subprocess.run(cmd, input=sql, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"psql failed: {r.stderr.strip()}")
    return r.stdout.strip()

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dsn", default=os.environ.get("DATABASE_URL"), help="defaults to $DATABASE_URL")
    ap.add_argument("--role", choices=["maintainer", "worker"])
    ap.add_argument("--name", help="display name, <= 40 chars")
    ap.add_argument("--rotate", metavar="LAB_ID", help="replace the key of this lab id")
    a = ap.parse_args(argv)
    if not a.dsn:
        ap.error("--dsn or DATABASE_URL is required")
    key, h = new_key()
    if a.rotate:
        try:
            lab_id = str(uuid.UUID(a.rotate))
        except ValueError:
            ap.error("--rotate needs a lab uuid")
        out = psql(a.dsn, "UPDATE labs SET key_hash = :'h' WHERE id = :'id'::uuid RETURNING id", {"h": h, "id": lab_id})
        if not out:
            sys.exit(f"no lab with id {lab_id}")
        print(f"rotated {lab_id}\nkey (shown once): {key}")
        return 0
    if not (a.role and a.name):
        ap.error("--role and --name are required unless --rotate is given")
    lab_id = psql(a.dsn, "INSERT INTO labs(name, key_hash, role, licence_accepted_at) VALUES (:'name', :'h', :'role', now()) RETURNING id",
                  {"name": a.name[:40], "h": h, "role": a.role})
    print(f"created {a.role} lab {lab_id} ({a.name[:40]})\nkey (shown once): {key}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
