#!/usr/bin/env bash
# Remote half of deploy/60_vm_worker.sh. Run as root on the worker host:
#   bash vm_worker_remote.sh <repo dir> <git ref> <owner/name> [claude version]     with /tmp/kogaion-worker.env and /tmp/kogaion-review.env in place
# Generic hardening from the spec: dedicated unprivileged users, rootless podman, root-owned env files, metadata endpoint blocked.
# The review timer is enabled only when review.env carries a non-empty CLAUDE_CODE_OAUTH_TOKEN and KOGAION_REVIEW_KEY.
set -euo pipefail
REPO_DIR="${1:?repo dir}"; GIT_REF="${2:?git ref}"; GITHUB_REPO="${3:?owner/name}"; CLAUDE_VERSION="${4:-stable}"
# git under sudo checks repo ownership against SUDO_UID, so the root-owned checkout reads as "dubious ownership"
git() { command git -c safe.directory="$REPO_DIR" "$@"; }
# the secrets in /tmp go on every exit path, including a failure halfway through
trap 'rm -f /tmp/kogaion-worker.env /tmp/kogaion-review.env' EXIT
export DEBIAN_FRONTEND=noninteractive
for f in worker review; do [ -s "/tmp/kogaion-$f.env" ] || { echo "/tmp/kogaion-$f.env missing" >&2; exit 2; }; done
mkuser() { id "$1" >/dev/null 2>&1 || useradd --system --create-home --home-dir "/var/lib/$1" --shell /usr/sbin/nologin "$1"
           rm -rf "/var/lib/$1/.ssh"; loginctl enable-linger "$1" >/dev/null 2>&1 || true; }
mkuser kogaion-worker; mkuser kogaion-review
# secrets first: into root-owned 0640 files before the slow apt step, so they never wait in /tmp
install -d -m 755 /etc/kogaion /var/lib/kogaion
install -o root -g kogaion-worker -m 640 /tmp/kogaion-worker.env /etc/kogaion/worker.env; rm -f /tmp/kogaion-worker.env
install -o root -g kogaion-review -m 640 /tmp/kogaion-review.env /etc/kogaion/review.env; rm -f /tmp/kogaion-review.env
apt-get update -qq >/dev/null; apt-get install -y -qq podman uidmap slirp4netns fuse-overlayfs git python3 iptables curl >/dev/null
# rootless podman's --cpus/--memory/--pids-limit need these cgroup v2 controllers delegated to the user's slice
dropin=/etc/systemd/system/user@.service.d/kogaion-delegate.conf; want="$(printf '[Service]\nDelegate=cpu cpuset memory pids io\n')"
delegate_changed=0
if [ "$(cat "$dropin" 2>/dev/null)" != "$want" ]; then
  install -d -m 755 "$(dirname "$dropin")"; printf '%s\n' "$want" > "$dropin"; systemctl daemon-reload; delegate_changed=1
fi
# a user manager started before the drop-in keeps the old delegation until it restarts
[ "$delegate_changed" = 0 ] || systemctl try-restart "user@$(id -u kogaion-worker).service" || true
grep -q '^kogaion-worker:' /etc/subuid || usermod --add-subuids 200000-265535 --add-subgids 200000-265535 kogaion-worker
install -d -o kogaion-worker -g kogaion-worker -m 750 /var/lib/kogaion/jobs
install -d -o kogaion-review -g kogaion-review -m 750 /var/lib/kogaion/reviews
# code: root-owned and world-readable; the service users never write it
install -d -m 755 "$(dirname "$REPO_DIR")"
# a branch must fast-forward (a diverged checkout stops the script); a tag or commit is just checked out
if [ -d "$REPO_DIR/.git" ]; then git -C "$REPO_DIR" fetch -q origin; git -C "$REPO_DIR" checkout -q "$GIT_REF"
  if git -C "$REPO_DIR" show-ref --verify --quiet "refs/remotes/origin/$GIT_REF"; then git -C "$REPO_DIR" pull -q --ff-only origin "$GIT_REF"; fi
else git clone -q "https://github.com/$GITHUB_REPO" "$REPO_DIR"; git -C "$REPO_DIR" checkout -q "$GIT_REF"; fi
chown -R root:root "$REPO_DIR"; chmod -R a+rX "$REPO_DIR"
set -a; . /etc/kogaion/worker.env; set +a
for f in "$KOGAION_DEPS_DIR/toolchain/bin/lean" "$KOGAION_DEPS_DIR/packages/mathlib" "$KOGAION_DEPS_DIR/lean4checker" "$KOGAION_DEPS_DIR/kogaion_check" "$KOGAION_LEAN_ROOT/lakefile.toml"; do
  sudo -u kogaion-worker test -r "$f" || { echo "$f missing or unreadable by kogaion-worker (run deploy/vm_deps_remote.sh)" >&2; exit 3; }
done
# the sandbox image: debian slim plus git (lake runs git on /deps/packages); built by the worker user for its own storage
img=localhost/kogaion-sandbox:bookworm; ctx="$(mktemp -d)"; chmod 755 "$ctx"
(cd / && sudo -u kogaion-worker XDG_RUNTIME_DIR="/run/user/$(id -u kogaion-worker)" podman build -q -t "$img" -f "$REPO_DIR/worker/sandbox.Containerfile" "$ctx" >/dev/null)
rmdir "$ctx"
[ "${KOGAION_PODMAN_IMAGE:-}" = "$img" ] || echo "note: worker.env sets KOGAION_PODMAN_IMAGE=${KOGAION_PODMAN_IMAGE:-<default>}, not $img"
# Claude Code CLI for the review user (headless claude -p); the OAuth token comes from /etc/kogaion/review.env
# The installer is saved to a file and checked before it runs (never piped into a shell); CLAUDE_VERSION (arg 4,
# default "stable") is the release it installs. kogaion-review.service puts ~/.local/bin on PATH, so no global symlink.
claude_bin=/var/lib/kogaion-review/.local/bin/claude
if ! sudo -u kogaion-review -H test -x "$claude_bin"; then
  inst="$(mktemp)"; curl -fsSL -o "$inst" https://claude.ai/install.sh
  test -s "$inst" || { echo "claude installer download is empty" >&2; rm -f "$inst"; exit 4; }
  chmod 644 "$inst"; sudo -u kogaion-review -H bash "$inst" "$CLAUDE_VERSION" >/dev/null; rm -f "$inst"
fi
echo "claude for kogaion-review: $(sudo -u kogaion-review -H "$claude_bin" --version 2>&1 | head -1)"
# metadata endpoint blocked for both service uids; other users keep their access
for u in kogaion-worker kogaion-review; do uid="$(id -u "$u")"
  iptables -C OUTPUT -d 169.254.169.254 -m owner --uid-owner "$uid" -j REJECT 2>/dev/null || iptables -A OUTPUT -d 169.254.169.254 -m owner --uid-owner "$uid" -j REJECT
done
apt-get install -y -qq iptables-persistent >/dev/null 2>&1 && netfilter-persistent save >/dev/null 2>&1 || echo "note: iptables-persistent unavailable; re-run this script after a reboot to restore the IMDS rules"
# systemd *user* units (rootless podman needs the user's own runtime directory), as the unit headers in worker/systemd/ say
install_units() { u="$1"; shift; for unit in "$@"; do
    install -D -o "$u" -g "$u" -m 644 "$REPO_DIR/worker/systemd/$unit" "/var/lib/$u/.config/systemd/user/$unit"
    sed -i "s#^WorkingDirectory=.*#WorkingDirectory=$REPO_DIR#" "/var/lib/$u/.config/systemd/user/$unit"; done
  chown -R "$u:$u" "/var/lib/$u/.config"; }
userctl() { u="$1"; shift; sudo -u "$u" XDG_RUNTIME_DIR="/run/user/$(id -u "$u")" systemctl --user "$@"; }
install_units kogaion-worker kogaion-worker.service
install_units kogaion-review kogaion-review.service kogaion-review.timer
userctl kogaion-worker daemon-reload; userctl kogaion-worker enable --now kogaion-worker.service
# a restart would kill a running sandbox build (containers are named kogaion-<tag>); skip it and say so
running="$(cd / && sudo -u kogaion-worker XDG_RUNTIME_DIR="/run/user/$(id -u kogaion-worker)" podman ps --format '{{.Names}}' 2>/dev/null | grep '^kogaion-' | tr '\n' ' ' || true)"
if [ -n "$running" ]; then
  echo "note: sandbox job running ($running); kogaion-worker.service NOT restarted. Restart it once the job is done (docs/OPS.md, Worker VM)"
else userctl kogaion-worker restart kogaion-worker.service; fi
userctl kogaion-review daemon-reload
if grep -Eq '^CLAUDE_CODE_OAUTH_TOKEN=.+' /etc/kogaion/review.env && grep -Eq '^KOGAION_REVIEW_KEY=.+' /etc/kogaion/review.env; then
  userctl kogaion-review enable --now kogaion-review.timer
else
  userctl kogaion-review disable --now kogaion-review.timer >/dev/null 2>&1 || true
  echo "note: review.env has no CLAUDE_CODE_OAUTH_TOKEN or KOGAION_REVIEW_KEY; kogaion-review.timer installed but left disabled"
fi
sleep 5; userctl kogaion-worker --no-pager status kogaion-worker.service | head -8 || true
echo "worker uid $(id -u kogaion-worker), review uid $(id -u kogaion-review), podman $(sudo -u kogaion-worker podman --version)"
echo "delegated controllers: $(cat "/sys/fs/cgroup/user.slice/user-$(id -u kogaion-worker).slice/cgroup.controllers" 2>/dev/null || echo unknown)"
