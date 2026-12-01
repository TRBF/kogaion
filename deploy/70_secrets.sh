#!/usr/bin/env bash
# Store one Key Vault secret from stdin:   printf '%s' "$VALUE" | deploy/70_secrets.sh <name>      or   deploy/70_secrets.sh <name> < file.pem
# List names only:                         deploy/70_secrets.sh --check
# Values never appear on a command line, in azure.env, or in this repository.
source "$(dirname "$0")/lib.sh"; deploy_init "$@"
if [ "$CHECK" = 1 ]; then
  az keyvault secret list --vault-name "$AZ_KEYVAULT_NAME" --query "[].{name:name,updated:attributes.updated}" -o table; exit 0
fi
name="${1:?usage: deploy/70_secrets.sh <pg-admin-password|pg-dsn|github-app-id|github-app-private-key|maintainer-key|worker-key|review-key|snapshot-key|review-claude-token|github-dispatch-token> < value}"
case "$name" in pg-admin-password|pg-dsn|github-app-id|github-app-private-key|maintainer-key|worker-key|review-key|snapshot-key|review-claude-token|github-dispatch-token) ;;
  *) echo "unknown secret name: $name" >&2; exit 2;; esac
[ -t 0 ] && { echo "pipe the value on stdin" >&2; exit 2; }
tmp="$(mktemp)"; trap 'rm -f "$tmp"' EXIT; chmod 600 "$tmp"; cat > "$tmp"
[ -s "$tmp" ] || { echo "empty value" >&2; exit 2; }
az keyvault secret set --vault-name "$AZ_KEYVAULT_NAME" --name "$name" --file "$tmp" --query "{name:name,updated:attributes.updated}" -o tsv
