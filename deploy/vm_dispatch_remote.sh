#!/usr/bin/env bash
# Remote half of deploy/65_vm_dispatch.sh. Run as root on the VM:
#   bash vm_dispatch_remote.sh <repo dir> <git ref>      with /tmp/kogaion-dispatch.env in place
# Installs the kogaion-dispatch user, /etc/kogaion/dispatch.env (root-owned 0640), /usr/local/bin/kogaion-dispatch and the
# kogaion-dispatch@<workflow> system units from <repo dir>/worker/systemd. The timers are enabled only when dispatch.env
# carries a non-empty GITHUB_DISPATCH_TOKEN; otherwise they are installed and left disabled.
set -euo pipefail
REPO_DIR="${1:?repo dir}"; GIT_REF="${2:?git ref}"
git() { command git -c safe.directory="$REPO_DIR" "$@"; }
trap 'rm -f /tmp/kogaion-dispatch.env' EXIT
[ -s /tmp/kogaion-dispatch.env ] || { echo "/tmp/kogaion-dispatch.env missing" >&2; exit 2; }
id kogaion-dispatch >/dev/null 2>&1 || useradd --system --no-create-home --home-dir /nonexistent --shell /usr/sbin/nologin kogaion-dispatch
install -d -m 755 /etc/kogaion
install -o root -g kogaion-dispatch -m 640 /tmp/kogaion-dispatch.env /etc/kogaion/dispatch.env; rm -f /tmp/kogaion-dispatch.env
[ -d "$REPO_DIR/.git" ] || { echo "$REPO_DIR is not a checkout; run deploy/60_vm_worker.sh first" >&2; exit 2; }
git -C "$REPO_DIR" fetch -q origin; git -C "$REPO_DIR" checkout -q "$GIT_REF"
if git -C "$REPO_DIR" show-ref --verify --quiet "refs/remotes/origin/$GIT_REF"; then git -C "$REPO_DIR" pull -q --ff-only origin "$GIT_REF"; fi
install -o root -g root -m 755 "$REPO_DIR/worker/kogaion-dispatch.sh" /usr/local/bin/kogaion-dispatch
timers=()
for unit in "$REPO_DIR"/worker/systemd/kogaion-dispatch@*; do
  install -o root -g root -m 644 "$unit" "/etc/systemd/system/$(basename "$unit")"
  case "$unit" in *.timer) timers+=("$(basename "$unit")");; esac
done
systemctl daemon-reload
if grep -Eq '^GITHUB_DISPATCH_TOKEN=.+' /etc/kogaion/dispatch.env; then
  systemctl enable --now "${timers[@]}" >/dev/null
  echo "dispatch timers enabled: ${timers[*]}"
else
  systemctl disable --now "${timers[@]}" >/dev/null 2>&1 || true
  echo "note: dispatch.env has no GITHUB_DISPATCH_TOKEN; timers installed but left disabled (store the token with deploy/70_secrets.sh github-dispatch-token and re-run)"
fi
systemctl list-timers --all --no-pager 'kogaion-dispatch@*' | head -8
