#!/usr/bin/env bash
# Install or update the VM-side dispatcher for the repository's scheduled workflows (see docs/OPS.md, "Schedules"):
#   deploy/65_vm_dispatch.sh            token read from Key Vault secret github-dispatch-token (empty: timers stay disabled)
#   DISPATCH_TOKEN=... deploy/65_vm_dispatch.sh   token from the environment instead
# --check prints the timer state only. GIT_REF (default main) selects the checkout the units are installed from.
source "$(dirname "$0")/lib.sh"; deploy_init "$@"
for v in VM_SSH VM_REPO_DIR GITHUB_REPO AZ_KEYVAULT_NAME; do [ -n "${!v:-}" ] || { echo "$v is empty in azure.env" >&2; exit 2; }; done
GIT_REF="${GIT_REF:-main}"
if [ "$CHECK" = 1 ]; then
  ssh -o BatchMode=yes -o ConnectTimeout=10 "$VM_SSH" 'systemctl list-timers --all --no-pager "kogaion-dispatch@*" 2>&1 | head -8; ls -l /etc/kogaion/dispatch.env 2>&1
    sudo journalctl -u "kogaion-dispatch@*" -n 5 --no-pager 2>&1 | tail -5' || true
  exit 0
fi
token="${DISPATCH_TOKEN:-}"
if [ -z "$token" ]; then
  token="$(az keyvault secret show --vault-name "$AZ_KEYVAULT_NAME" -n github-dispatch-token --query value -o tsv 2>/dev/null || true)"
fi
[ -n "$token" ] || say "note: no dispatch token (DISPATCH_TOKEN unset and Key Vault has no github-dispatch-token); timers will be installed disabled"
umask 077
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT; chmod 700 "$tmp"
cat > "$tmp/dispatch.env" <<EOT
GITHUB_REPO=$GITHUB_REPO
GITHUB_DISPATCH_TOKEN=$token
EOT
chmod 600 "$tmp/dispatch.env"
scp -q "$tmp/dispatch.env" "$VM_SSH:/tmp/kogaion-dispatch.env"
ssh "$VM_SSH" "sudo bash -s -- '$VM_REPO_DIR' '$GIT_REF'" < "$REPO_ROOT/deploy/vm_dispatch_remote.sh"
note "dispatcher" "installed from $GIT_REF; timers $( [ -n "$token" ] && echo enabled || echo disabled )"
