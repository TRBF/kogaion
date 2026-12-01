#!/usr/bin/env bash
# Set up or update the worker and the review job on the VM over ssh. Secrets come from the environment, never from azure.env:
#   WORKER_KEY=... REVIEW_KEY=... CLAUDE_TOKEN=... deploy/60_vm_worker.sh [--deps]
# --deps also builds KOGAION_DEPS_DIR from VM_HUNT_REPO_DIR (slow: copies Mathlib, links lean4checker, builds kogaion_check).
# --check prints state only. GIT_REF (default main) selects the branch the worker runs. API_URL (default
# https://$API_DOMAIN) overrides the API address written into both env files, e.g. the Container App's own FQDN before the
# custom domain exists. Without CLAUDE_TOKEN the review timer is installed but left disabled. CLAUDE_VERSION (default
# stable) is the Claude Code release installed for the review user on a fresh host.
source "$(dirname "$0")/lib.sh"; deploy_init "$@"
for v in VM_SSH VM_REPO_DIR VM_DEPS_DIR API_DOMAIN GITHUB_REPO; do [ -n "${!v:-}" ] || { echo "$v is empty in azure.env" >&2; exit 2; }; done
API_URL="${API_URL:-https://$API_DOMAIN}"
power="$(az vm get-instance-view -g "$AZ_RESOURCE_GROUP" -n "$VM_NAME" --query "instanceView.statuses[?starts_with(code,'PowerState')].displayStatus" -o tsv)"
note "vm power" "$power"
if [ "$CHECK" = 1 ]; then
  [ "$power" = "VM running" ] && ssh -o BatchMode=yes -o ConnectTimeout=10 "$VM_SSH" 'for u in kogaion-worker kogaion-review; do id "$u" 2>&1; done
    sudo -u kogaion-worker XDG_RUNTIME_DIR=/run/user/$(id -u kogaion-worker) systemctl --user is-active kogaion-worker.service 2>&1
    sudo -u kogaion-review XDG_RUNTIME_DIR=/run/user/$(id -u kogaion-review) systemctl --user is-active kogaion-review.timer 2>&1
    sudo -u kogaion-worker podman --version 2>&1; ls -l /etc/kogaion/ 2>&1; sudo iptables -S OUTPUT 2>/dev/null | grep -c 169.254.169.254 || echo "no IMDS rule"' || true
  exit 0
fi
for v in WORKER_KEY REVIEW_KEY; do [ -n "${!v:-}" ] || { echo "export $v first (see Step 4 of plan 3 Task 10)" >&2; exit 2; }; done
[ -n "${CLAUDE_TOKEN:-}" ] || say "note: CLAUDE_TOKEN is empty; the review timer stays disabled until this is re-run with it"
if [ "$power" != "VM running" ]; then az vm start -g "$AZ_RESOURCE_GROUP" -n "$VM_NAME" -o none; sleep 20; fi
deps=0; for a in "$@"; do [ "$a" = "--deps" ] && deps=1; done
if [ "$deps" = 1 ]; then
  [ -n "${VM_HUNT_REPO_DIR:-}" ] || { echo "VM_HUNT_REPO_DIR is empty in azure.env" >&2; exit 2; }
  ssh "$VM_SSH" "sudo bash -s -- '$VM_HUNT_REPO_DIR' '$VM_DEPS_DIR' '$VM_REPO_DIR'" < "$REPO_ROOT/deploy/vm_deps_remote.sh"
fi
umask 077  # the env files carry keys: private from the first byte, here and (the copy keeps the mode) in the VM's /tmp
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT; chmod 700 "$tmp"
cat > "$tmp/worker.env" <<EOT
KOGAION_API_URL=$API_URL
KOGAION_WORKER_KEY=$WORKER_KEY
KOGAION_LEAN_ROOT=$VM_REPO_DIR/lean/OpenProblems
KOGAION_DEPS_DIR=$VM_DEPS_DIR
KOGAION_PODMAN_IMAGE=localhost/kogaion-sandbox:bookworm
EOT
cat > "$tmp/review.env" <<EOT
KOGAION_API_URL=$API_URL
KOGAION_REVIEW_KEY=$REVIEW_KEY
KOGAION_REVIEW_DIR=/var/lib/kogaion/reviews
CLAUDE_CODE_OAUTH_TOKEN=${CLAUDE_TOKEN:-}
EOT
chmod 600 "$tmp/worker.env" "$tmp/review.env"
scp -q "$tmp/worker.env" "$VM_SSH:/tmp/kogaion-worker.env"; scp -q "$tmp/review.env" "$VM_SSH:/tmp/kogaion-review.env"
ssh "$VM_SSH" "sudo bash -s -- '$VM_REPO_DIR' '${GIT_REF:-main}' '$GITHUB_REPO' '${CLAUDE_VERSION:-stable}'" < "$REPO_ROOT/deploy/vm_worker_remote.sh"
say "== heartbeat"
out=""; for i in $(seq 1 18); do out="$(curl -fs --max-time 20 "$API_URL/toolchain" || true)"; [[ "$out" == *'"lean":"lean'* ]] && break; sleep 10; done
say "toolchain -> $out"
[[ "$out" == *'"lean":"lean'* ]]
