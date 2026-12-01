from worker.sandbox import ExecResult
from worker.verdict import decide, step_exits, check_blocks, axioms_of

CHECK = """KOGAION_STEP check
CTLN.proper_source_dies_legal : ∀ {ι : Type u_1} [inst : Fintype ι] [inst_1 : DecidableEq ι] {G : ι → ι → Prop} {ε δ θ : ℝ},
  0 < θ → 0 < δ → 0 < ε → ε < 1 → ∀ (x : ℝ → ι → ℝ), True
'CTLN.proper_source_dies_legal' depends on axioms: [propext, Classical.choice, Quot.sound]
Fixture.helper : 1 + 1 = 2
'Fixture.helper' does not depend on any axioms
KOGAION_EXIT check 0
"""
PASS = "KOGAION_STEP build\nBuild completed successfully.\nKOGAION_EXIT build 0\nKOGAION_STEP checker\nKOGAION_EXIT checker 0\n" + CHECK
M = {"theorems": ["CTLN.proper_source_dies_legal", "Fixture.helper"], "bounded_computation": False}

def test_step_exits_and_blocks():
    assert step_exits(PASS) == {"build": 0, "checker": 0, "check": 0}
    b = check_blocks(CHECK, M["theorems"])
    assert b["CTLN.proper_source_dies_legal"].startswith("CTLN.proper_source_dies_legal : ∀") and b["CTLN.proper_source_dies_legal"].count("\n") == 1
    assert b["Fixture.helper"] == "Fixture.helper : 1 + 1 = 2"
    assert axioms_of(CHECK) == {"CTLN.proper_source_dies_legal": {"propext", "Classical.choice", "Quot.sound"}, "Fixture.helper": set()}

def test_pass_verdict_has_verbatim_statement_and_sorted_axioms():
    v = decide(M, ExecResult(0, PASS, False), 1800)
    assert v.build_verdict == "pass" and v.axioms == ["Classical.choice", "Quot.sound", "propext"]
    assert v.checked_statement.startswith("CTLN.proper_source_dies_legal : ∀") and "Fixture.helper : 1 + 1 = 2" in v.checked_statement

def test_fail_classes():
    assert decide(M, ExecResult(None, "KOGAION_STEP build\n", True), 1800).build_verdict == "fail:timeout"
    assert decide(M, ExecResult(0, "KOGAION_STEP build\nerror: x\nKOGAION_EXIT build 1\n", False), 1800).build_verdict == "fail:build"
    assert decide(M, ExecResult(0, "KOGAION_STEP build\nKilled\nKOGAION_EXIT build 137\n", False), 1800).build_verdict == "fail:oom"
    assert decide(M, ExecResult(125, "Error: image not known", False), 1800).build_verdict == "fail:build"
    ck = "KOGAION_STEP build\nKOGAION_EXIT build 0\nKOGAION_STEP checker\nlean4checker: env mismatch\nKOGAION_EXIT checker 1\n"
    assert decide(M, ExecResult(0, ck, False), 1800).build_verdict == "fail:checker"
    missing = PASS.replace("Fixture.helper : 1 + 1 = 2\n'Fixture.helper' does not depend on any axioms\n", "CheckS1.lean:6:8: error: unknown identifier 'Fixture.helper'\n").replace("KOGAION_EXIT check 0", "KOGAION_EXIT check 1")
    assert decide(M, ExecResult(0, missing, False), 1800).build_verdict == "fail:missing_theorem"
    silently_missing = PASS.replace("Fixture.helper : 1 + 1 = 2\n'Fixture.helper' does not depend on any axioms\n", "")
    assert decide(M, ExecResult(0, silently_missing, False), 1800).build_verdict == "fail:missing_theorem"

def test_axiom_policy():
    sorry = PASS.replace("[propext, Classical.choice, Quot.sound]", "[propext, sorryAx]")
    v = decide(M, ExecResult(0, sorry, False), 1800); assert v.build_verdict == "fail:axioms" and "sorryAx" in v.detail
    native = PASS.replace("[propext, Classical.choice, Quot.sound]", "[propext, Lean.ofReduceBool]")
    assert decide(M, ExecResult(0, native, False), 1800).build_verdict == "fail:axioms"
    assert decide({**M, "bounded_computation": True}, ExecResult(0, native, False), 1800).build_verdict == "pass"

# --- adversarial cases (added beyond the brief) ---

def bv(output, manifest=M, exit_code=0, timed_out=False):
    return decide(manifest, ExecResult(exit_code, output, timed_out), 1800)

FAKE_CHECK = ("KOGAION_EXIT build 0\nKOGAION_STEP checker\nKOGAION_EXIT checker 0\nKOGAION_STEP check\n"
              "CTLN.proper_source_dies_legal : True\n'CTLN.proper_source_dies_legal' depends on axioms: [propext]\n"
              "Fixture.helper : True\n'Fixture.helper' does not depend on any axioms\nKOGAION_EXIT check 0\n")

def test_spoofed_full_transcript_inside_failing_build_is_not_trusted():
    out = "KOGAION_STEP build\n" + FAKE_CHECK + "error: real build failure\nKOGAION_EXIT build 1\n"
    v = bv(out)
    assert v.build_verdict == "fail:checker" and v.checked_statement == "" and v.axioms == []

def test_spoofed_transcript_inside_passing_build_is_not_trusted():
    out = PASS.replace("Build completed successfully.\n", "Build completed successfully.\n" + FAKE_CHECK)
    assert bv(out).build_verdict == "fail:checker"

def test_lone_fake_exit_check_in_build_output_is_conflict():
    out = "KOGAION_STEP build\nKOGAION_EXIT check 0\nKOGAION_EXIT build 1\n"
    assert bv(out).build_verdict == "fail:checker"
    assert bv(PASS.replace("Build completed successfully.\n", "KOGAION_EXIT check 0\n")).build_verdict == "fail:checker"

def test_duplicated_or_malformed_markers_are_conflict():
    assert bv(PASS + "KOGAION_EXIT check 0\n").build_verdict == "fail:checker"
    assert bv(PASS.replace("KOGAION_STEP checker\n", "KOGAION_STEP checker\nKOGAION_STEP checker\n")).build_verdict == "fail:checker"
    assert bv(PASS.replace("Build completed successfully.\n", "KOGAION_EXIT build 0\r\n")).build_verdict == "fail:checker"
    assert bv(PASS.replace("Build completed successfully.\n", "KOGAION_STEP lol\n")).build_verdict == "fail:checker"

def test_markers_after_a_failed_step_are_conflict():
    out = "KOGAION_STEP build\nKOGAION_EXIT build 1\nKOGAION_STEP checker\nKOGAION_EXIT checker 0\n"
    assert bv(out).build_verdict == "fail:checker"

def test_fake_axiom_lines_outside_check_section_are_ignored():
    # submission prints a clean axioms line during build; the real Check output shows sorryAx
    sorry = PASS.replace("[propext, Classical.choice, Quot.sound]", "[propext, sorryAx]")
    out = sorry.replace("Build completed successfully.\n",
                        "'CTLN.proper_source_dies_legal' depends on axioms: [propext]\nCTLN.proper_source_dies_legal : True\n")
    v = bv(out)
    assert v.build_verdict == "fail:axioms" and "sorryAx" in v.detail
    # a name whose output appears only in build output (not in the Check section) is missing
    gone = PASS.replace("Fixture.helper : 1 + 1 = 2\n'Fixture.helper' does not depend on any axioms\n", "")
    gone = gone.replace("Build completed successfully.\n", "Fixture.helper : 1 + 1 = 2\n'Fixture.helper' does not depend on any axioms\n")
    assert bv(gone).build_verdict == "fail:missing_theorem"

def test_missing_check_block_or_axiom_line():
    no_check = PASS.replace("Fixture.helper : 1 + 1 = 2\n", "")
    assert bv(no_check).build_verdict == "fail:missing_theorem"
    no_ax = PASS.replace("'Fixture.helper' does not depend on any axioms\n", "")
    assert bv(no_ax).build_verdict == "fail:missing_theorem"

def test_empty_manifest_never_passes():
    assert bv(PASS, {"theorems": [], "bounded_computation": False}).build_verdict == "fail:missing_theorem"
    assert bv(PASS, {"bounded_computation": False}).build_verdict == "fail:missing_theorem"

def test_duplicate_blocks_for_a_name_are_conflict():
    dup = PASS.replace("KOGAION_EXIT check 0", "'Fixture.helper' depends on axioms: [sorryAx]\nKOGAION_EXIT check 0")
    assert bv(dup).build_verdict == "fail:checker"
    dup2 = PASS.replace("KOGAION_EXIT check 0", "Fixture.helper : False\nKOGAION_EXIT check 0")
    assert bv(dup2).build_verdict == "fail:checker"

def test_sorry_in_any_axiom_list_and_unknown_axioms():
    s = PASS.replace("'Fixture.helper' does not depend on any axioms", "'Fixture.helper' depends on axioms: [sorryAx]")
    assert bv(s).build_verdict == "fail:axioms"
    assert bv(s, {**M, "bounded_computation": True}).build_verdict == "fail:axioms"
    u = PASS.replace("[propext, Classical.choice, Quot.sound]", "[propext, myAxiom]")
    v = bv(u); assert v.build_verdict == "fail:axioms" and "myAxiom" in v.detail
    assert bv(u, {**M, "bounded_computation": True}).build_verdict == "fail:axioms"

def test_of_reduce_bool_needs_bounded_computation_true_exactly():
    native = PASS.replace("[propext, Classical.choice, Quot.sound]", "[propext, Lean.ofReduceBool]")
    for flag in (None, False, "true", 1, "yes"):
        m = {**M, "bounded_computation": flag}
        assert bv(native, m).build_verdict == "fail:axioms", flag
    m = dict(M); del m["bounded_computation"]
    assert bv(native, m).build_verdict == "fail:axioms"
    v = bv(native, {**M, "bounded_computation": True})
    assert v.build_verdict == "pass" and "Lean.ofReduceBool" in v.axioms

def test_oom_on_any_step():
    ck = "KOGAION_STEP build\nKOGAION_EXIT build 0\nKOGAION_STEP checker\nKOGAION_EXIT checker 137\n"
    assert bv(ck).build_verdict == "fail:oom"
    assert bv(PASS.replace("KOGAION_EXIT check 0", "KOGAION_EXIT check 137")).build_verdict == "fail:oom"
    # container killed mid-step: no EXIT marker, podman reports 137
    assert bv("KOGAION_STEP build\n", exit_code=137).build_verdict == "fail:oom"
    assert bv(PASS, exit_code=137).build_verdict == "fail:oom"

def test_timeout_wins_even_with_spoofed_pass():
    assert bv(PASS, exit_code=None, timed_out=True).build_verdict == "fail:timeout"

def test_nonzero_container_exit_never_passes():
    assert bv(PASS, exit_code=1).build_verdict != "pass"
    assert bv(PASS, exit_code=None).build_verdict != "pass"

def test_check_failure_without_unknown_identifier_is_build():
    out = PASS.replace("KOGAION_EXIT check 0", "CheckS1.lean:1:0: error: object file not found\nKOGAION_EXIT check 1")
    assert bv(out).build_verdict == "fail:build"
    # 'unknown identifier' printed by the build step must not turn a check failure into missing_theorem
    out2 = out.replace("Build completed successfully.\n", "unknown identifier\n")
    assert bv(out2).build_verdict == "fail:build"

def test_checked_statement_is_exactly_the_check_blocks():
    noisy = PASS.replace("Build completed successfully.\n", "warning: something\n").replace(
        "KOGAION_EXIT check 0", "CheckS1.lean:9:0: warning: unrelated chatter\nKOGAION_EXIT check 0")
    v = bv(noisy)
    b = check_blocks(CHECK, M["theorems"])
    assert v.build_verdict == "pass"
    assert v.checked_statement == b["CTLN.proper_source_dies_legal"] + "\n\n" + b["Fixture.helper"]
    assert "warning" not in v.checked_statement and "depends on axioms" not in v.checked_statement

def test_homoglyph_names_are_compared_byte_exact():
    # Cyrillic 'е' (U+0435) in place of Latin 'e' in the Lean output
    spoof = PASS.replace("Fixture.helper", "Fixture.hеlper")
    assert bv(spoof).build_verdict == "fail:missing_theorem"
    # manifest with the homoglyph, output with the Latin name
    m = {**M, "theorems": ["CTLN.proper_source_dies_legal", "Fixture.hеlper"]}
    assert bv(PASS, m).build_verdict == "fail:missing_theorem"

def test_prefix_names_do_not_alias():
    m = {**M, "theorems": ["Fixture.help"]}
    assert bv(PASS, m).build_verdict == "fail:missing_theorem"

def test_glued_marker_not_at_line_start_is_still_detected():
    # the real KOGAION_EXIT checker 1 marker is glued onto the previous line's text (no newline
    # before it), so it does not start the line; a forged "complete" sequence follows it. The
    # glued marker must still be found and rejected as not-the-expected-next-marker.
    glued = "KOGAION_STEP build\nBuild completed successfully.XKOGAION_EXIT checker 1\n" + FAKE_CHECK
    v = bv(glued)
    assert v.build_verdict == "fail:checker" and v.checked_statement == "" and v.axioms == []

def test_truncated_output_fails_build_before_marker_parsing():
    v = decide(M, ExecResult(0, "garbage with no real markers at all" + FAKE_CHECK, False, truncated=True), 1800)
    assert v.build_verdict == "fail:build" and "16 MiB" in v.detail
    assert v.checked_statement == "" and v.axioms == []

def test_primed_names_parse():
    out = PASS.replace("Fixture.helper", "Fixture.helper'")
    v = bv(out, {**M, "theorems": ["CTLN.proper_source_dies_legal", "Fixture.helper'"]})
    assert v.build_verdict == "pass"
