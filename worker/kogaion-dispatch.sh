#!/usr/bin/env bash
# Fallback trigger for the repository's scheduled workflows. GitHub's own `schedule` events never fired for this
# repository (not once in the first two days, with the crons correct and the workflows active), so the VM dispatches
# them on the same cadence through the workflow_dispatch API. Installed by deploy/vm_dispatch_remote.sh as
# /usr/local/bin/kogaion-dispatch and run by the kogaion-dispatch@<workflow>.timer units.
#   kogaion-dispatch shared-snapshot.yml
# Needs GITHUB_REPO (owner/name) and GITHUB_DISPATCH_TOKEN (fine-grained PAT, Actions: read and write) in the environment.
set -euo pipefail
wf="${1:?workflow file, e.g. shared-snapshot.yml}"
: "${GITHUB_REPO:?GITHUB_REPO is unset}" "${GITHUB_DISPATCH_TOKEN:?GITHUB_DISPATCH_TOKEN is unset}"
body="$(mktemp)"; trap 'rm -f "$body"' EXIT
code="$(curl -sS -o "$body" -w '%{http_code}' -X POST \
  -H "Authorization: Bearer $GITHUB_DISPATCH_TOKEN" -H "Accept: application/vnd.github+json" -H "X-GitHub-Api-Version: 2022-11-28" \
  "https://api.github.com/repos/$GITHUB_REPO/actions/workflows/$wf/dispatches" -d '{"ref":"main"}')"
if [ "$code" = 204 ]; then echo "dispatched $wf"; exit 0; fi
echo "dispatch of $wf failed: HTTP $code $(tr -d '\n' < "$body" | head -c 300)" >&2
exit 1
