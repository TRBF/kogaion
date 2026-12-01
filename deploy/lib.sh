#!/usr/bin/env bash
# Shared helpers for deploy/*.sh. Source only. Every script starts with:
#   source "$(dirname "$0")/lib.sh"; deploy_init "$@"
# and treats the --check flag as "print state, change nothing".
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENV_FILE="${KOGAION_AZURE_ENV:-$REPO_ROOT/deploy/azure.env}"
CHECK=0

deploy_init() {
  for a in "$@"; do [ "$a" = "--check" ] && CHECK=1; done
  if [ ! -f "$ENV_FILE" ]; then
    echo "missing $ENV_FILE; copy deploy/azure.env.example to deploy/azure.env and fill it in" >&2; exit 2
  fi
  set -a; # shellcheck disable=SC1090
  source "$ENV_FILE"; set +a
  for v in AZ_RESOURCE_GROUP AZ_LOCATION; do
    [ -n "${!v:-}" ] || { echo "$v is empty in $ENV_FILE" >&2; exit 2; }
  done
  command -v az >/dev/null || { echo "az CLI not installed" >&2; exit 2; }
  az account show --query name -o tsv >/dev/null 2>&1 || { echo "az is not logged in; run: az login" >&2; exit 2; }
  [ -z "${AZ_SUBSCRIPTION:-}" ] || az account set --subscription "$AZ_SUBSCRIPTION"
}

say()  { printf '%s\n' "$*"; }
note() { printf '  %-30s %s\n' "$1" "$2"; }
# run CMD...: print the command in --check mode, otherwise execute it.
run()  { if [ "$CHECK" = 1 ]; then say "  (would run) $*"; else "$@"; fi; }
# exists CMD...: true when the az query prints something; errors are silenced.
exists() { [ -n "$("$@" -o tsv 2>/dev/null || true)" ]; }
