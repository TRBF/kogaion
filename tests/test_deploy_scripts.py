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
