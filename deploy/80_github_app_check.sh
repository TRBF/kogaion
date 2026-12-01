#!/usr/bin/env bash
# Verify the archive bot's GitHub App: does the App id + private key stored in Key Vault sign a token GitHub
# accepts, is the App installed on $GITHUB_REPO, and does that installation carry the permissions
# api/archive.py needs? Read-only; never writes a secret to disk and never prints one.
#
# Usage:
#   deploy/80_github_app_check.sh --check   print whether the two Key Vault secrets exist (names + update
#                                            times only) and whether GITHUB_REPO is set. No GitHub API calls.
#   deploy/80_github_app_check.sh           read github-app-id / github-app-private-key from Key Vault, sign
#                                            a 9-minute RS256 JWT with openssl, call GET /app and
#                                            GET /repos/$GITHUB_REPO/installation, print the App slug, the
#                                            installation id and its permission map, and exit non-zero with a
#                                            clear message if the App is not installed on the repo or is
#                                            missing a required permission.
source "$(dirname "$0")/lib.sh"; deploy_init "$@"
: "${AZ_KEYVAULT_NAME:?set AZ_KEYVAULT_NAME in deploy/azure.env}"

# api/archive.py's open_archive_pr() calls GitHubClient.add_labels() (api/github_client.py), which POSTs
# /repos/<repo>/issues/<number>/labels to add the "bot" (and, for informal submissions, "informal") label to
# the PR it just opened. GitHub Apps need the "issues" repository permission for that endpoint even when
# <number> names a pull request -- "pull_requests: write" alone gets a 403 on that call. So the three
# permissions the App must have, beyond the "metadata: read" every App gets automatically, are:
REQUIRED_PERMS="contents:write pull_requests:write issues:write"

secret() { az keyvault secret show --vault-name "$AZ_KEYVAULT_NAME" -n "$1" --query value -o tsv 2>/dev/null || true; }

if [ "$CHECK" = 1 ]; then
  say "== github-app-* secrets in $AZ_KEYVAULT_NAME"
  for n in github-app-id github-app-private-key; do
    updated="$(az keyvault secret show --vault-name "$AZ_KEYVAULT_NAME" -n "$n" --query attributes.updated -o tsv 2>/dev/null || true)"
    if [ -n "$updated" ]; then note "$n" "stored, updated $updated"; else note "$n" "not yet stored"; fi
  done
  if [ -n "${GITHUB_REPO:-}" ]; then note "GITHUB_REPO" "$GITHUB_REPO"; else note "GITHUB_REPO" "unset in $ENV_FILE"; fi
  exit 0
fi

[ -n "${GITHUB_REPO:-}" ] || { echo "GITHUB_REPO is empty in $ENV_FILE" >&2; exit 2; }
app_id="$(secret github-app-id)"
key="$(secret github-app-private-key)"
[ -n "$app_id" ] || { echo "github-app-id not yet stored in Key Vault $AZ_KEYVAULT_NAME; run deploy/70_secrets.sh github-app-id first" >&2; exit 2; }
[ -n "$key" ] || { echo "github-app-private-key not yet stored in Key Vault $AZ_KEYVAULT_NAME; run deploy/70_secrets.sh github-app-private-key first" >&2; exit 2; }
key="${key//\\n/$'\n'}"   # accept a key stored with literal \n, same tolerance as api/github_app.py's from_env()

b64url() { openssl base64 -A | tr '+/' '-_' | tr -d '='; }
now="$(date +%s)"
hdr="$(printf '{"alg":"RS256","typ":"JWT"}' | b64url)"
pl="$(printf '{"iat":%d,"exp":%d,"iss":"%s"}' $((now - 60)) $((now + 540)) "$app_id" | b64url)"
sig="$(printf '%s.%s' "$hdr" "$pl" | openssl dgst -sha256 -sign <(printf '%s' "$key") | b64url)"
jwt="$hdr.$pl.$sig"

api() { curl -fsS -H "Authorization: Bearer $jwt" -H "Accept: application/vnd.github+json" -H "X-GitHub-Api-Version: 2022-11-28" "https://api.github.com$1"; }

app_json="$(api /app)" || { echo "GET /app failed: the stored app id / private key do not sign a token GitHub accepts" >&2; exit 2; }
say "== app"
note "slug" "$(printf '%s' "$app_json" | jq -r .slug)"
note "id" "$(printf '%s' "$app_json" | jq -r .id)"

inst_json="$(api "/repos/$GITHUB_REPO/installation")" || { echo "the App is not installed on $GITHUB_REPO (GET /repos/$GITHUB_REPO/installation failed)" >&2; exit 1; }
say "== installation"
note "installation_id" "$(printf '%s' "$inst_json" | jq -r .id)"
note "account" "$(printf '%s' "$inst_json" | jq -r .account.login)"

say "== permissions"
printf '%s' "$inst_json" | jq -r '.permissions | to_entries[] | "  \(.key)=\(.value)"'

missing=""
for req in $REQUIRED_PERMS; do
  k="${req%%:*}"; v="${req##*:}"
  have="$(printf '%s' "$inst_json" | jq -r --arg k "$k" '.permissions[$k] // "none"')"
  case "$have" in
    "$v"|admin) ;;
    *) missing="$missing $k(have=$have,need=$v)";;
  esac
done
[ -z "$missing" ] || { echo "installation is missing required permissions:$missing" >&2; exit 1; }

say "== ok"
note "required permissions present" "$REQUIRED_PERMS"
