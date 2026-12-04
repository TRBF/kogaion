import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
CLAUDE_PLUGIN = ROOT / "plugin"
GEMINI_PLUGIN = ROOT / "gemini-plugin"

ALLOWED_MANIFEST_KEYS = {
    "$schema",
    "name",
    "displayName",
    "description",
    "version",
    "disabled",
    "logo",
    "suggestedPrompts",
    "skills",
    "author",
    "homepage",
    "repository",
    "license",
    "keywords",
    "extensions",
}

VALID_ANTIGRAVITY_TOOLS = {
    "read_file",
    "write_file",
    "edit_file",
    "run_command",
    "manage_task",
    "search_web",
    "send_message",
}

GEMINI_MODEL_TIERS = {"pro", "flash", "flash_lite", "inherit"}

EXPECTED_AGENT_TIERS = {
    "scout.md": "flash",        # Carbon (orchestrator/discovery-like)
    "lit-checker.md": "flash",  # Carbon (literature triage)
    "solver.md": "pro",         # Neon (deep mathematical solving)
    "computer.md": "pro",       # Neon (computational math)
    "verifier.md": "pro",       # Neon (adversarial verification)
    "formalizer.md": "pro",     # Neon (Lean 4 formalization)
}


def _split_frontmatter(text: str) -> tuple[str, str]:
    match = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.DOTALL)
    assert match is not None, "Missing YAML frontmatter"
    return match.group(1), match.group(2).strip()


def test_gemini_plugin_manifest_valid():
    manifest_path = GEMINI_PLUGIN / "plugin.json"
    assert manifest_path.is_file()
    data = json.loads(manifest_path.read_text())

    unknown = set(data.keys()) - ALLOWED_MANIFEST_KEYS
    assert not unknown, f"Unknown manifest keys: {unknown}"

    assert re.fullmatch(r"^[a-z0-9]+(-[a-z0-9]+)*$", data["name"])
    assert data["name"] == "kogaion"
    assert data["displayName"] == "kogaion"
    assert data["version"]
    assert data["description"]

    logo_path = GEMINI_PLUGIN / data["logo"]
    assert logo_path.is_file(), f"Missing logo asset: {logo_path}"

    prompts = data.get("suggestedPrompts", [])
    assert 1 <= len(prompts) <= 3
    assert all(isinstance(p, str) and p.strip() for p in prompts)


def test_plugins_coexist_without_conflict():
    # Claude plugin stays intact under plugin/ and .claude/
    assert (ROOT / ".claude-plugin" / "marketplace.json").is_file()
    assert (CLAUDE_PLUGIN / ".claude-plugin" / "plugin.json").is_file()
    assert not (CLAUDE_PLUGIN / "plugin.json").exists()
    assert not (CLAUDE_PLUGIN / ".antigravity-plugin").exists()
    assert (ROOT / ".claude" / "agents").resolve() == (CLAUDE_PLUGIN / "agents").resolve()
    assert (ROOT / ".claude" / "skills").resolve() == (CLAUDE_PLUGIN / "skills").resolve()

    # Gemini / Antigravity plugin lives under gemini-plugin/ and .agents/plugins/kogaion
    assert (GEMINI_PLUGIN / "plugin.json").is_file()
    assert not (GEMINI_PLUGIN / ".claude-plugin").exists()
    assert (ROOT / ".agents" / "plugins" / "kogaion").resolve() == GEMINI_PLUGIN.resolve()


def test_agents_parity_and_gemini_only_models():
    claude_agents = sorted(p.name for p in (CLAUDE_PLUGIN / "agents").glob("*.md"))
    gemini_agents = sorted(p.name for p in (GEMINI_PLUGIN / "agents").glob("*.md"))
    assert gemini_agents == claude_agents
    assert len(gemini_agents) == 6

    for filename in gemini_agents:
        claude_fm, claude_body = _split_frontmatter((CLAUDE_PLUGIN / "agents" / filename).read_text())
        gemini_fm, gemini_body = _split_frontmatter((GEMINI_PLUGIN / "agents" / filename).read_text())

        # Exact same system prompt body as the Claude plugin
        assert gemini_body == claude_body, f"Prompt body drift in {filename}"

        # Claude plugin still uses opus; Gemini plugin uses Carbon (flash) / Neon (pro) only
        assert re.search(r"^model:\s*opus\s*$", claude_fm, re.MULTILINE)
        model_match = re.search(r"^model:\s*(\S+)(?:\s+#.*)?$", gemini_fm, re.MULTILINE)
        assert model_match is not None, f"Missing model in {filename}"
        assert model_match.group(1) == EXPECTED_AGENT_TIERS[filename]
        assert model_match.group(1) in GEMINI_MODEL_TIERS
        assert "opus" not in gemini_fm.lower()
        assert "claude" not in gemini_fm.lower()

        # Subagent flags
        assert re.search(r"^subagent:\s*true\s*$", gemini_fm, re.MULTILINE)
        assert re.search(r"^mainAgent:\s*false\s*$", gemini_fm, re.MULTILINE)

        # Antigravity native tools only
        tools = re.findall(r"^\s*-\s*(\S+)\s*$", gemini_fm, re.MULTILINE)
        assert tools, f"No tools listed in {filename}"
        invalid_tools = set(tools) - VALID_ANTIGRAVITY_TOOLS
        assert not invalid_tools, f"Invalid Antigravity tools in {filename}: {invalid_tools}"


def test_skills_parity_and_frontmatter():
    claude_skills = sorted(p.parent.name for p in (CLAUDE_PLUGIN / "skills").glob("*/SKILL.md"))
    gemini_skills = sorted(p.parent.name for p in (GEMINI_PLUGIN / "skills").glob("*/SKILL.md"))
    assert gemini_skills == claude_skills
    assert gemini_skills == ["attack", "hunt", "setup"]

    for skill_name in gemini_skills:
        skill_path = GEMINI_PLUGIN / "skills" / skill_name / "SKILL.md"
        fm, body = _split_frontmatter(skill_path.read_text())
        name_match = re.search(r"^name:\s*(\S+)\s*$", fm, re.MULTILINE)
        assert name_match is not None and name_match.group(1) == skill_name
        assert re.search(r"^description:\s*.+$", fm, re.MULTILINE)
        assert body
        assert "opus" not in body.lower()
