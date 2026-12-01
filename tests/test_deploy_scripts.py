import pathlib, subprocess
ROOT = pathlib.Path(__file__).resolve().parents[1]
DEPLOY = ROOT / "deploy"
REQUIRED = {"AZ_RESOURCE_GROUP", "AZ_LOCATION", "AZ_PG_SERVER", "AZ_PG_ADMIN", "AZ_ACR_NAME", "AZ_KEYVAULT_NAME",
            "AZ_CONTAINERAPP_ENV", "AZ_CONTAINERAPP_NAME", "AZ_LOG_WORKSPACE", "API_DOMAIN", "GITHUB_REPO", "VM_NAME", "VM_SSH",
            "VM_REPO_DIR", "VM_HUNT_REPO_DIR", "VM_DEPS_DIR"}

def scripts():
    return sorted(DEPLOY.glob("*.sh"))

def test_deploy_scripts_exist_and_parse():
    assert any(s.name == "lib.sh" for s in scripts())
    for s in scripts():
        subprocess.run(["bash", "-n", str(s)], check=True)

def test_deploy_scripts_follow_conventions():
    for s in scripts():
        txt = s.read_text()
        # strict mode comes from lib.sh for every script that sources it; the remote halves set it themselves
        assert "set -euo pipefail" in txt or 'source "$(dirname "$0")/lib.sh"' in txt, s.name
        if s.name in ("lib.sh", "vm_worker_remote.sh", "vm_deps_remote.sh", "vm_dispatch_remote.sh"):
            continue
        assert 'source "$(dirname "$0")/lib.sh"; deploy_init "$@"' in txt, s.name

def test_azure_env_example_has_every_name_and_no_secrets():
    txt = (DEPLOY / "azure.env.example").read_text()
    names = set()
    for line in txt.splitlines():
        body = line.split("#", 1)[0].strip()
        if not body:
            continue
        k, v = body.split("=", 1)
        names.add(k.strip())
        assert "postgres" not in v.lower() and "@" not in v and "BEGIN" not in v, f"{k} looks like a secret"
    assert REQUIRED <= names, REQUIRED - names

def test_gitignore_covers_private_deploy_files():
    gi = (ROOT / ".gitignore").read_text().splitlines()
    assert "deploy/azure.env" in gi and "deploy/.env" in gi

SECRET_VARS = ("$pw", "${pw", "$enc", "${enc", "$dsn", "${dsn", "$stored", "${stored")

def test_postgres_script_matches_the_spec_and_never_prints_secrets():
    txt = (DEPLOY / "10_postgres.sh").read_text()
    for line in txt.splitlines():
        code = line.split(" #", 1)[0]
        if any(w in code for w in ("say ", "note ", "echo ")):
            assert not any(v in code for v in SECRET_VARS), f"prints a secret: {line}"
    for needle in ("openssl rand -base64 32", "70_secrets.sh", "--version 16", "--tier Burstable", "--sku-name Standard_B1ms",
                   "--storage-size 32", "--backup-retention 7", "--zonal-resiliency Disabled", "-n azure.extensions",
                   "AllowAllAzureServicesAndResourcesWithinAzureIps", "api.ipify.org", "kogaion_ci", "sslmode=require"):
        assert needle in txt, needle

def test_vm_worker_scripts_match_the_plan_and_never_print_secrets():
    local = (DEPLOY / "60_vm_worker.sh").read_text()
    remote = (DEPLOY / "vm_worker_remote.sh").read_text()
    deps = (DEPLOY / "vm_deps_remote.sh").read_text()
    for line in local.splitlines():
        for w in ("say ", "note ", "echo "):
            if w in line:
                printed = line.split(w, 1)[1]
                assert not any(v in printed for v in ("$WORKER_KEY", "$REVIEW_KEY", "$CLAUDE_TOKEN", "${CLAUDE_TOKEN")), line
    for needle in ("vm_deps_remote.sh", "vm_worker_remote.sh", "KOGAION_WORKER_KEY=", "KOGAION_REVIEW_KEY=",
                   "CLAUDE_CODE_OAUTH_TOKEN=", "KOGAION_DEPS_DIR=", "KOGAION_LEAN_ROOT=", "/toolchain"):
        assert needle in local, needle
    for needle in ("Delegate=cpu cpuset memory pids io", "--shell /usr/sbin/nologin", "enable-linger", "--add-subuids",
                   "-o root -g kogaion-worker -m 640", "-o root -g kogaion-review -m 640", "169.254.169.254",
                   "--uid-owner", "chown -R root:root", "kogaion-worker.service", "kogaion-review.timer"):
        assert needle in remote, needle
    for needle in ("toolchain", "packages", "lean4checker", "kogaion_check", "kogaion_check.src.sha256", "chmod -R a+rX"):
        assert needle in deps, needle

def test_containerapp_scripts_match_the_spec():
    app = (DEPLOY / "30_containerapp.sh").read_text()
    for needle in ("--min-replicas 0", "--max-replicas 2", "--system-assigned", "--registry-identity system", "--target-port 8080",
                   "--ingress external", "Key Vault Secrets User", "AcrPull", "keyvaultref:", "identityref:system",
                   "DATABASE_URL=secretref:pg-dsn", "github-app-private-key:GITHUB_APP_PRIVATE_KEY", "Microsoft.App", "Microsoft.OperationalInsights"):
        assert needle in app, needle
    build = (DEPLOY / "40_build_deploy.sh").read_text()
    assert "az acr build" in build and "--file api/Dockerfile" in build and "/health" in build
    assert "docker build" not in build and "podman" not in build  # the laptop never builds images

def test_domain_script_waits_for_dns_before_touching_the_app():
    txt = (DEPLOY / "50_domain.sh").read_text()
    assert "kogaion-lab" not in txt  # the domain comes from API_DOMAIN
    assert "--wait-minutes" in txt and "DNS not yet in place" in txt
    assert "command -v dig" in txt and "python3" in txt  # dig when present, stdlib fallback otherwise
    # nothing is added or bound before the DNS wait loop has passed
    assert txt.index("exit 3") < txt.index("az containerapp hostname add") < txt.index("az containerapp hostname bind")
    assert "--validation-method CNAME" in txt and "customDomainVerificationId" in txt

def test_vm_worker_env_files_never_sit_world_readable():
    local = (DEPLOY / "60_vm_worker.sh").read_text()
    remote = (DEPLOY / "vm_worker_remote.sh").read_text()
    # local: private umask before the env files are written, and explicit 600 before they are copied
    assert "umask 077" in local and local.index("umask 077") < local.index('cat > "$tmp/worker.env"')
    assert 'chmod 600 "$tmp/worker.env" "$tmp/review.env"' in local
    assert local.index('chmod 600 "$tmp/worker.env"') < local.index("scp ")
    # remote: the /tmp copies go on every exit path, and move into /etc/kogaion before the slow apt step
    trap = "trap 'rm -f /tmp/kogaion-worker.env /tmp/kogaion-review.env' EXIT"
    assert trap in remote and remote.index(trap) < remote.index("apt-get")
    assert remote.index("/etc/kogaion/worker.env") < remote.index("apt-get")
    assert remote.index("/etc/kogaion/review.env") < remote.index("apt-get")

def test_vm_worker_remote_review_path_restart_skip_and_loud_pull():
    remote = (DEPLOY / "vm_worker_remote.sh").read_text()
    unit = (ROOT / "worker" / "systemd" / "kogaion-review.service").read_text()
    # no global symlink into the review user's home: the unit carries PATH instead
    assert "/usr/local/bin/claude" not in remote
    assert "Environment=PATH=%h/.local/bin:/usr/local/bin:/usr/bin:/bin" in unit
    # a running sandbox job is never killed by a re-run
    assert "podman ps" in remote and "kogaion-" in remote
    # the checkout update fails loudly
    assert "--ff-only" in remote and "|| true\nelse git clone" not in remote
    pull_line = next(l for l in remote.splitlines() if "pull -q --ff-only" in l)
    assert "|| true" not in pull_line
    # the Claude installer is downloaded to a file and checked before it runs
    assert "curl -fsSL https://claude.ai/install.sh | bash" not in remote and "install.sh" in remote and "test -s" in remote

def test_acr_admin_user_disabled_explicitly():
    assert "--admin-enabled false" in (DEPLOY / "20_keyvault_acr.sh").read_text()

def test_build_deploy_revision_suffix_is_unique_per_deploy():
    build = (DEPLOY / "40_build_deploy.sh").read_text()
    assert "--revision-suffix" in build and "%H%M%S" in build

def test_sandbox_base_image_is_pinned_by_digest():
    import re
    froms = [l for l in (ROOT / "worker" / "sandbox.Containerfile").read_text().splitlines() if l.startswith("FROM ")]
    assert froms and all(re.search(r"@sha256:[0-9a-f]{64}$", l) for l in froms), froms

def test_vm_worker_remote_git_trusts_the_root_owned_checkout_under_sudo():
    remote = (DEPLOY / "vm_worker_remote.sh").read_text()
    shim = 'git() { command git -c safe.directory="$REPO_DIR" "$@"; }'
    assert shim in remote and remote.index(shim) < remote.index('git -C "$REPO_DIR" fetch')


def test_dispatch_timers_mirror_the_workflow_crons():
    """The VM dispatcher stands in for GitHub's schedule events; each timer must fire at the minutes the workflow's cron names."""
    import re
    wf = ROOT / ".github" / "workflows"
    units = ROOT / "worker" / "systemd"
    expected = {"shared-snapshot": "*:03,18,33,48:00", "archive-merge": "*:17:00", "traffic": "*:23:00", "shared-health": "06:23:00 UTC"}
    for name, cal in expected.items():
        cron = re.search(r'cron: "([^"]+)"', (wf / f"{name}.yml").read_text()).group(1)
        timer = (units / f"kogaion-dispatch@{name}.timer").read_text()
        assert f"OnCalendar=*-*-* {cal}" in timer, (name, cal)
        minutes = cron.split()[0]
        assert all(m.zfill(2) in cal for m in minutes.split(",")), (name, cron, cal)
    service = (units / "kogaion-dispatch@.service").read_text()
    assert "User=kogaion-dispatch" in service and "EnvironmentFile=/etc/kogaion/dispatch.env" in service
    remote = (DEPLOY / "vm_dispatch_remote.sh").read_text()
    assert "-o root -g kogaion-dispatch -m 640" in remote and "trap 'rm -f /tmp/kogaion-dispatch.env' EXIT" in remote
    local = (DEPLOY / "65_vm_dispatch.sh").read_text()
    assert "umask 077" in local and "github-dispatch-token" in local and "$token" not in [l.split("say ", 1)[1] for l in local.splitlines() if "say " in l]
    assert "github-dispatch-token" in (DEPLOY / "70_secrets.sh").read_text()
