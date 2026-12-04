"""neon.ts is the reference instance's deployment: two functions and one schedule trigger per scheduled workflow.
The triggers stand in for GitHub's schedule events (which never fire for this repository), so each must fire on the
minutes the workflow's own cron names, and the cron function must know every workflow it is asked to dispatch."""
import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[1]
NEON = (ROOT / "neon.ts").read_text()
CRON_FN = (ROOT / "functions" / "cron" / "index.ts").read_text()
WORKFLOWS = ROOT / ".github" / "workflows"

def triggers():
    block = re.search(r"triggers: \{(.*?)\n  \},", NEON, re.S).group(1)
    out = {}
    for m in re.finditer(r'"([\w-]+)": \{ type: "schedule", function: "cron", cron: "([^"]+)", functionPath: "([^"]+)" \}', block):
        out[m.group(1)] = (m.group(2), m.group(3))
    return out

def test_every_scheduled_workflow_has_a_trigger_on_its_own_cron():
    scheduled = {}
    for wf in sorted(WORKFLOWS.glob("*.yml")):
        m = re.search(r'^\s+- cron: "([^"]+)"', wf.read_text(), re.M)
        if m:
            scheduled[wf.stem] = m.group(1)
    trig = triggers()
    assert set(trig) == set(scheduled), (set(trig) ^ set(scheduled))
    for name, cron in scheduled.items():
        assert trig[name] == (cron, f"/dispatch/{name}.yml"), (name, trig[name], cron)

def test_cron_function_dispatches_exactly_the_scheduled_workflows():
    allowed = set(re.findall(r'"([\w-]+\.yml)"', re.search(r"WORKFLOWS: ReadonlySet<string> = new Set\(\[(.*?)\]\)", CRON_FN, re.S).group(1)))
    assert allowed == {f"{name}.yml" for name in triggers()}

def test_neon_config_carries_no_secret_values():
    for line in NEON.splitlines():
        code = line.split("//", 1)[0]
        assert "ghp_" not in code and "github_pat_" not in code and "BEGIN" not in code
        if "process.env" in code:
            assert re.search(r"process\.env\[name\]|process\.env\.[A-Z_]+", code), line
    assert 'customDomains: ["api.kogaion-lab.com"]' in NEON
    assert "DATABASE_URL" not in NEON   # injected by Neon, never declared

def test_function_slugs_are_valid_and_match_their_directories():
    slugs = re.findall(r'^\s{4}(\w+): \{\n\s+name:', NEON, re.M)
    assert slugs == ["api", "cron"]
    for s in slugs:
        assert re.fullmatch(r"[a-z0-9]{1,20}", s) and (ROOT / "functions" / s / "index.ts").is_file()
        assert f'source: "./functions/{s}/index.ts"' in NEON

def test_gitignore_covers_neon_and_node_files():
    gi = (ROOT / ".gitignore").read_text().splitlines()
    for name in ("node_modules/", ".neon", ".env", ".env.local", "deploy/.env"):
        assert name in gi, name
