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
        if s.name in ("lib.sh", "vm_worker_remote.sh", "vm_deps_remote.sh"):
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
