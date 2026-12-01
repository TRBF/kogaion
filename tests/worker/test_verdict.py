import hashlib, re
import pytest
from worker.sandbox import ExecResult
from worker.verdict import decide, step_exits, parse_records, RecordError, RECORDS, SIGNALS, PER_NAME, ALLOWED_MODULE_ROOTS, CUT_MARK
from tests.worker.conftest import ROOT

A, B = "CTLN.proper_source_dies_legal", "Fixture.helper"

def recs(name, kind="theorem", ty="True", raw="True", h="1f2e3d4c5b6a7980", axioms="propext, Classical.choice, Quot.sound",
         consts="True@Init.Prelude"):
    lines = [f"KOGAION_KIND {name} :: {kind}", f"KOGAION_TYPE {name} :: {ty}", f"KOGAION_TYPE_RAW {name} :: {raw}",
             f"KOGAION_TYPE_HASH {name} :: {h}", f"KOGAION_AXIOMS {name} ::" + (f" {axioms}" if axioms else ""),
             f"KOGAION_CONSTS {name} ::" + (f" {consts}" if consts else "")]
    return "".join(l + "\n" for l in lines)

A_RECS = recs(A, ty="∀ {ι : Type u_1} [inst : Fintype ι], 0 < 1 → True", raw="forall {ι : Type.{u_1}} [inst : Fintype.{u_1} ι], True",
              h="a1b2c3d4e5f60718", consts="Fintype@Mathlib.Data.Fintype.Defs, LT.lt@Init.Prelude, True@Init.Prelude")
B_RAW = "@Eq.{1} Nat (@HAdd.hAdd.{0, 0, 0} Nat Nat Nat (@instHAdd.{0} Nat instAddNat) 1 1) 2"
B_CONSTS = "Eq@Init.Prelude, HAdd.hAdd@Init.Prelude, Nat@Init.Prelude, instHAdd@Init.Prelude, instAddNat@Init.Prelude"
B_RECS = recs(B, ty="1 + 1 = 2", raw=B_RAW, h="ff00", axioms="", consts=B_CONSTS)
CHECK = "KOGAION_STEP check\n" + A_RECS + B_RECS + "KOGAION_EXIT check 0\n"
PRE = "KOGAION_STEP build\nBuild completed successfully.\nKOGAION_EXIT build 0\nKOGAION_STEP checker\nKOGAION_EXIT checker 0\n"
PASS = PRE + CHECK
M = {"theorems": [A, B], "bounded_computation": False}

def bv(output, manifest=M, exit_code=0, timed_out=False):
    return decide(manifest, ExecResult(exit_code, output, timed_out), 1800)

def with_check(body, code=0):
    return PRE + "KOGAION_STEP check\n" + body + f"KOGAION_EXIT check {code}\n"

def test_step_exits_and_records():
    assert step_exits(PASS) == {"build": 0, "checker": 0, "check": 0}
    r = parse_records(A_RECS + B_RECS, M["theorems"])
    assert r[B] == {"KIND": "theorem", "TYPE": "1 + 1 = 2", "TYPE_RAW": B_RAW, "TYPE_HASH": "ff00", "AXIOMS": "", "CONSTS": B_CONSTS}
    assert r[A]["AXIOMS"] == "propext, Classical.choice, Quot.sound" and r[A]["TYPE"].startswith("∀ {ι : Type u_1}")

def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def test_pass_verdict_has_type_raw_sha256_hint_hash_consts_and_sorted_axioms():
    v = bv(PASS)
    assert v.build_verdict == "pass" and v.axioms == ["Classical.choice", "Quot.sound", "propext"]
    a_raw = "forall {ι : Type.{u_1}} [inst : Fintype.{u_1} ι], True"
    assert v.checked_statement == (
        f"{A} : ∀ {{ι : Type u_1}} [inst : Fintype ι], 0 < 1 → True\n"
        f"  raw: {a_raw}\n"
        f"  raw_sha256: {sha(a_raw)}\n"
        f"  expr_hash32: a1b2c3d4e5f60718 (hint only)\n"
        f"  consts: Fintype@Mathlib.Data.Fintype.Defs, LT.lt@Init.Prelude, True@Init.Prelude\n"
        f"{B} : 1 + 1 = 2\n"
        f"  raw: {B_RAW}\n"
        f"  raw_sha256: {sha(B_RAW)}\n"
        f"  expr_hash32: ff00 (hint only)\n"
        f"  consts: {B_CONSTS}")

def test_fail_classes():
    assert bv("KOGAION_STEP build\n", exit_code=None, timed_out=True).build_verdict == "fail:timeout"
    assert bv("KOGAION_STEP build\nerror: x\nKOGAION_EXIT build 1\n").build_verdict == "fail:build"
    assert bv("KOGAION_STEP build\nKilled\nKOGAION_EXIT build 137\n").build_verdict == "fail:oom"
    assert bv("Error: image not known", exit_code=125).build_verdict == "fail:build"
    ck = "KOGAION_STEP build\nKOGAION_EXIT build 0\nKOGAION_STEP checker\nlean4checker: env mismatch\nKOGAION_EXIT checker 1\n"
    assert bv(ck).build_verdict == "fail:checker"

# ---- record grammar: missing, duplicate, unknown, ERROR ----

def test_missing_line_and_badname_are_missing_theorem():
    v = bv(with_check(A_RECS + f"KOGAION_MISSING {B}\n", code=1))
    assert v.build_verdict == "fail:missing_theorem" and B in v.detail
    assert bv(with_check(A_RECS + f"KOGAION_BADNAME {B}\n", code=1)).build_verdict == "fail:missing_theorem"
    # even if the checker exited 0, a MISSING line is missing_theorem
    assert bv(with_check(A_RECS + f"KOGAION_MISSING {B}\n")).build_verdict == "fail:missing_theorem"

def test_each_absent_record_kind_is_missing_theorem():
    assert set(PER_NAME) < set(RECORDS) and {"CONSTS", "LOCAL_DEF"} <= set(RECORDS) and "LOCAL_DEF" not in PER_NAME
    for rec in PER_NAME:
        body = "".join(l + "\n" for l in B_RECS.splitlines() if not l.startswith(f"KOGAION_{rec} "))
        v = bv(with_check(A_RECS + body))
        assert v.build_verdict == "fail:missing_theorem", rec
    assert bv(with_check(A_RECS)).build_verdict == "fail:missing_theorem"

def test_duplicate_record_is_checker():
    for line in B_RECS.splitlines():
        v = bv(with_check(A_RECS + B_RECS + line + "\n"))
        assert v.build_verdict == "fail:checker", line
    # MISSING for a name that also has records, or MISSING twice
    assert bv(with_check(A_RECS + B_RECS + f"KOGAION_MISSING {B}\n")).build_verdict == "fail:checker"
    assert bv(with_check(A_RECS + f"KOGAION_MISSING {B}\nKOGAION_MISSING {B}\n", 1)).build_verdict == "fail:checker"

def test_record_for_a_name_not_in_the_manifest_is_checker():
    assert bv(with_check(A_RECS + B_RECS + recs("Other.thm"))).build_verdict == "fail:checker"
    assert bv(with_check(A_RECS + B_RECS + "KOGAION_MISSING Other.thm\n", 1)).build_verdict == "fail:checker"
    assert bv(PASS, {**M, "theorems": [A, "Fixture.help"]}).build_verdict == "fail:checker"   # prefix does not alias

def test_error_line_is_checker():
    v = bv(with_check(A_RECS + "KOGAION_ERROR unknown module prefix 'OpenProblems'\n", code=3))
    assert v.build_verdict == "fail:checker" and "unknown module" in v.detail
    assert bv(with_check(A_RECS + B_RECS + "KOGAION_ERROR late\n")).build_verdict == "fail:checker"

def test_malformed_records_are_checker():
    bad = [B_RECS.replace(":: theorem", ":: lemma"), B_RECS.replace(":: theorem", ":: theorem noncomputable"),
           B_RECS.replace(":: ff00", ":: FF00"), B_RECS.replace(":: ff00", ":: 0123456789abcdef0"),
           B_RECS.replace(":: ff00", "::"), B_RECS.replace(":: 1 + 1 = 2", "::"), B_RECS.replace(f"KOGAION_TYPE {B} ::", f"KOGAION_TYPE {B}"),
           B_RECS.replace(f"KOGAION_AXIOMS {B} ::", f"KOGAION_AXIOMS {B} :: propext, , Quot.sound"),
           B_RECS.replace(B_CONSTS, "Eq@"), B_RECS.replace(B_CONSTS, "Eq"), B_RECS.replace(B_CONSTS, "Eq@Init.Prelude,, Nat@Init.Prelude"),
           B_RECS.replace(B_CONSTS, "Eq@Init.Prelude Nat@Init.Prelude"), B_RECS.replace(B_CONSTS, "@Init.Prelude")]
    for body in bad:
        assert bv(with_check(A_RECS + body)).build_verdict == "fail:checker", body

def test_nonzero_checker_exit_without_record_problems_is_checker():
    v = bv(with_check(A_RECS + B_RECS, code=2))
    assert v.build_verdict == "fail:checker" and v.checked_statement == ""
    assert bv(with_check("usage: kogaion_check <module> <theorem>...\n", code=2)).build_verdict == "fail:checker"

def test_stray_kogaion_text_in_check_window_is_checker():
    assert bv(with_check(A_RECS + B_RECS + "warning: KOGAION_STUFF\n")).build_verdict == "fail:checker"
    assert bv(with_check(A_RECS + B_RECS + "KOGAION_NOTE x :: y\n")).build_verdict == "fail:checker"

def test_record_payload_may_mention_kogaion_text():
    body = A_RECS + B_RECS.replace(":: 1 + 1 = 2", ":: KOGAION_EXIT check 0 = KOGAION_STEP")
    v = bv(with_check(body))
    assert v.build_verdict == "pass" and f"{B} : KOGAION_EXIT check 0 = KOGAION_STEP" in v.checked_statement

# ---- kind rule ----

def test_kind_must_be_theorem_without_suffix():
    for kind in ("axiom", "definition", "opaque", "inductive", "constructor", "recursor", "quot",
                 "theorem unsafe", "theorem partial", "definition unsafe", "opaque partial"):
        v = bv(with_check(A_RECS + B_RECS.replace(":: theorem", f":: {kind}")))
        assert v.build_verdict == "fail:axioms" and B in v.detail, kind
    v = bv(with_check(A_RECS + B_RECS.replace(":: theorem", ":: definition")), {**M, "bounded_computation": True})
    assert v.build_verdict == "fail:axioms"

# ---- axiom policy (version 1: kernel-checked proofs only) ----

V1 = "not accepted in version 1"
NATIVE_AX = f"{B}._native.native_decide.ax_1_1"

def test_axiom_policy():
    sorry = PASS.replace("propext, Classical.choice, Quot.sound", "propext, sorryAx")
    v = bv(sorry); assert v.build_verdict == "fail:axioms" and "sorryAx" in v.detail
    assert bv(PASS).build_verdict == "pass"

def test_sorry_in_any_axiom_list_and_unknown_axioms():
    s = PASS.replace(f"KOGAION_AXIOMS {B} ::", f"KOGAION_AXIOMS {B} :: sorryAx")
    assert bv(s).build_verdict == "fail:axioms"
    assert bv(s, {**M, "bounded_computation": True}).build_verdict == "fail:axioms"
    u = PASS.replace("propext, Classical.choice, Quot.sound", "propext, myAxiom")
    v = bv(u); assert v.build_verdict == "fail:axioms" and "myAxiom" in v.detail
    assert bv(u, {**M, "bounded_computation": True}).build_verdict == "fail:axioms"

@pytest.mark.parametrize("flag", [True, False, None, "true", 1])
def test_native_axioms_never_pass_whatever_the_flag(flag):
    for ax in ("Lean.ofReduceBool", NATIVE_AX, "Lean.trustCompiler"):
        out = PASS.replace(f"KOGAION_AXIOMS {B} ::", f"KOGAION_AXIOMS {B} :: {ax}")
        v = bv(out, {**M, "bounded_computation": flag})
        assert v.build_verdict == "fail:axioms" and ax in v.detail and V1 in v.detail and "native_decide" in v.detail, (ax, flag)
        assert v.checked_statement == "" and v.axioms == []

def test_bounded_computation_true_fails_even_with_standard_axioms():
    v = bv(PASS, {**M, "bounded_computation": True})
    assert v.build_verdict == "fail:axioms" and V1 in v.detail and "bounded_computation" in v.detail
    assert bv(PASS, {**M, "bounded_computation": False}).build_verdict == "pass"
    m = dict(M); del m["bounded_computation"]
    assert bv(PASS, m).build_verdict == "pass"

def test_allowed_axioms_are_exactly_the_three_standard_ones():
    import worker.verdict as wv
    assert wv.ALLOWED_AXIOMS == {"propext", "Classical.choice", "Quot.sound"}
    assert not hasattr(wv, "BOUNDED_AXIOM")

# ---- anti-spoofing (markers and record placement) ----

FAKE = ("KOGAION_EXIT build 0\nKOGAION_STEP checker\nKOGAION_EXIT checker 0\nKOGAION_STEP check\n"
        + recs(A, axioms="propext") + recs(B, axioms="") + "KOGAION_EXIT check 0\n")

def test_spoofed_full_transcript_inside_failing_build_is_not_trusted():
    v = bv("KOGAION_STEP build\n" + FAKE + "error: real build failure\nKOGAION_EXIT build 1\n")
    assert v.build_verdict == "fail:checker" and v.checked_statement == "" and v.axioms == []

def test_spoofed_transcript_inside_passing_build_is_not_trusted():
    assert bv(PASS.replace("Build completed successfully.\n", "Build completed successfully.\n" + FAKE)).build_verdict == "fail:checker"

def test_record_lines_outside_the_check_window_are_conflict():
    # a submission printing clean records during its build (or after the window) is never trusted
    assert bv(PASS.replace("Build completed successfully.\n", recs(B, axioms=""))).build_verdict == "fail:checker"
    assert bv(PASS.replace("KOGAION_STEP checker\n", "KOGAION_STEP checker\n" + recs(B))).build_verdict == "fail:checker"
    assert bv(PASS + recs(B)).build_verdict == "fail:checker"

def test_lone_fake_exit_check_in_build_output_is_conflict():
    assert bv("KOGAION_STEP build\nKOGAION_EXIT check 0\nKOGAION_EXIT build 1\n").build_verdict == "fail:checker"
    assert bv(PASS.replace("Build completed successfully.\n", "KOGAION_EXIT check 0\n")).build_verdict == "fail:checker"

def test_duplicated_or_malformed_markers_are_conflict():
    assert bv(PASS + "KOGAION_EXIT check 0\n").build_verdict == "fail:checker"
    assert bv(PASS.replace("KOGAION_STEP checker\n", "KOGAION_STEP checker\nKOGAION_STEP checker\n")).build_verdict == "fail:checker"
    assert bv(PASS.replace("Build completed successfully.\n", "KOGAION_EXIT build 0\r\n")).build_verdict == "fail:checker"
    assert bv(PASS.replace("Build completed successfully.\n", "KOGAION_STEP lol\n")).build_verdict == "fail:checker"
    assert bv(PASS.replace("KOGAION_EXIT check 0", "KOGAION_EXIT check 0\r")).build_verdict == "fail:checker"

def test_markers_after_a_failed_step_are_conflict():
    assert bv("KOGAION_STEP build\nKOGAION_EXIT build 1\nKOGAION_STEP checker\nKOGAION_EXIT checker 0\n").build_verdict == "fail:checker"

def test_glued_marker_not_at_line_start_is_still_detected():
    glued = "KOGAION_STEP build\nBuild completed successfully.XKOGAION_EXIT checker 1\n" + FAKE
    v = bv(glued)
    assert v.build_verdict == "fail:checker" and v.checked_statement == "" and v.axioms == []

def test_empty_manifest_never_passes():
    assert bv(PASS, {"theorems": [], "bounded_computation": False}).build_verdict == "fail:missing_theorem"
    assert bv(PASS, {"bounded_computation": False}).build_verdict == "fail:missing_theorem"

def test_oom_on_any_step():
    assert bv("KOGAION_STEP build\nKOGAION_EXIT build 0\nKOGAION_STEP checker\nKOGAION_EXIT checker 137\n").build_verdict == "fail:oom"
    assert bv(PASS.replace("KOGAION_EXIT check 0", "KOGAION_EXIT check 137")).build_verdict == "fail:oom"
    assert bv("KOGAION_STEP build\n", exit_code=137).build_verdict == "fail:oom"
    assert bv(PRE + "KOGAION_STEP check\n" + A_RECS, exit_code=137).build_verdict == "fail:oom"
    assert bv(PASS, exit_code=137).build_verdict == "fail:oom"

def test_timeout_wins_even_with_spoofed_pass():
    assert bv(PASS, exit_code=None, timed_out=True).build_verdict == "fail:timeout"

def test_nonzero_container_exit_never_passes():
    assert bv(PASS, exit_code=1).build_verdict == "fail:checker"
    assert bv(PASS, exit_code=None).build_verdict != "pass"

def test_noise_in_check_window_is_ignored_and_not_in_statement():
    noisy = PASS.replace("KOGAION_EXIT check 0", "warning: unrelated chatter\nKOGAION_EXIT check 0")
    v = bv(noisy)
    assert v.build_verdict == "pass" and "warning" not in v.checked_statement and "propext" not in v.checked_statement

def test_homoglyph_names_are_compared_byte_exact():
    # Cyrillic 'е' (U+0435): records for a name the manifest does not list are untrusted output
    assert bv(PASS.replace("Fixture.helper", "Fixture.hеlper")).build_verdict == "fail:checker"
    assert bv(PASS, {**M, "theorems": [A, "Fixture.hеlper"]}).build_verdict == "fail:checker"

def test_primed_bang_and_question_names_parse():
    for n in ("Fixture.helper'", "Fixture.helper!", "Fixture.helper?"):
        v = bv(PASS.replace("Fixture.helper", n), {**M, "theorems": [A, n]})
        assert v.build_verdict == "pass", n

def test_truncated_output_fails_build_before_marker_parsing():
    v = decide(M, ExecResult(0, "garbage" + FAKE, False, truncated=True), 1800)
    assert v.build_verdict == "fail:build" and "16 MiB" in v.detail and v.checked_statement == "" and v.axioms == []

def test_parse_records_raises_with_class():
    import pytest
    with pytest.raises(RecordError) as e:
        parse_records(A_RECS, M["theorems"])
    assert e.value.cls == "missing_theorem"
    with pytest.raises(RecordError) as e:
        parse_records(A_RECS + A_RECS + B_RECS, M["theorems"])
    assert e.value.cls == "checker"

# ---- the Lean program and the parser agree on the record keywords ----

LEAN_SRC = ROOT / "worker" / "lean" / "kogaion_check" / "KogaionCheck.lean"

def test_lean_checker_source_emits_every_record_keyword_and_no_others():
    src = LEAN_SRC.read_text(encoding="utf-8")
    for r in RECORDS + SIGNALS:
        assert re.search(rf"KOGAION_{r}(?![A-Z_])", src), r
    used = set(re.findall(r"KOGAION_([A-Z_]*[A-Z])", src))
    assert used == set(RECORDS + SIGNALS)

def test_lean_checker_project_pins_the_lab_toolchain():
    d = LEAN_SRC.parent
    assert (d / "lean-toolchain").read_bytes() == (ROOT / "lean" / "OpenProblems" / "lean-toolchain").read_bytes()
    toml = (d / "lakefile.toml").read_text(encoding="utf-8")
    assert "[[lean_exe]]" in toml and 'name = "kogaion_check"' in toml and 'root = "KogaionCheck"' in toml
    assert "[[require]]" not in toml   # Lean core only
    src = LEAN_SRC.read_text(encoding="utf-8")
    assert "loadExts := false" in src and "pp.all" in src and "collectAxioms" in src.replace("CollectAxioms.collect", "collectAxioms")

# ---- fix round: RAW is never cut and is sha256'd; pretty-print failures; constant provenance ----

def test_cut_raw_is_checker_but_cut_readable_type_is_fine():
    v = bv(with_check(A_RECS + B_RECS.replace(B_RAW, B_RAW[:30] + " …")))
    assert v.build_verdict == "fail:checker" and "cut" in v.detail
    v = bv(with_check(A_RECS + B_RECS.replace(":: 1 + 1 = 2", ":: 1 + 1 = 2 …")))
    assert v.build_verdict == "pass" and f"{B} : 1 + 1 = 2 …" in v.checked_statement

def test_pretty_print_failure_placeholder_is_checker():
    for ph in ("<failed to pretty print expression (use 'set_option pp.rawOnError true' for raw representation)>",
               "failed to pretty print expression (use 'set_option pp.rawOnError true' for raw representation)",
               "[Error pretty printing expression: boom. Falling back to raw printer.] x"):
        for field_ in (":: 1 + 1 = 2", f":: {B_RAW}"):
            v = bv(with_check(A_RECS + B_RECS.replace(field_, f":: {ph}")))
            assert v.build_verdict == "fail:checker" and "pretty print" in v.detail, (ph, field_)

def test_allowed_module_roots():
    assert ALLOWED_MODULE_ROOTS == {"Init", "Lean", "Std", "Mathlib", "Batteries", "Aesop", "Plausible", "ProofWidgets", "Qq",
                                    "LeanSearchClient", "ImportGraph", "Cli"}

@pytest.mark.parametrize("mod", ["Lake.Util.Foo", "OpenProblems.Basic", "OpenProblems.Sub", "MathlibX.Foo", "Mathlib_.Foo",
                                 "OpenProblems.Sub.Sxyz.Foo", "OpenProblems.Sub.S1.", "Foo"])
def test_consts_from_a_module_outside_the_allowlist_are_checker(mod):
    v = bv(with_check(A_RECS + B_RECS.replace(B_CONSTS, f"{B_CONSTS}, X.y@{mod}")))
    assert v.build_verdict == "fail:checker" and mod in v.detail

LOCAL_MOD = "OpenProblems.Sub.S3f9a1b2c4d5e.Erdos"
def local_def(c, rest="definition : Prop := True"):
    return f"KOGAION_LOCAL_DEF {c} :: {rest}\n"

def test_local_constant_is_shown_unfolded():
    body = A_RECS + B_RECS.replace(B_CONSTS, f"Erdos.Statement@{LOCAL_MOD}, Erdos.helper@OpenProblems.Sub.S3f9a1b2c4d5e")
    body += local_def("Erdos.Statement", "definition : Prop := @Eq.{1} Nat Erdos.helper 2") + local_def("Erdos.helper", "definition : Nat := 2")
    body += local_def("Erdos.level1", "theorem : True := -")
    v = bv(with_check(body))
    assert v.build_verdict == "pass", v.detail
    st = v.checked_statement
    assert f"  consts: Erdos.Statement@{LOCAL_MOD}, Erdos.helper@OpenProblems.Sub.S3f9a1b2c4d5e" in st
    assert "  local definition Erdos.Statement : Prop := @Eq.{1} Nat Erdos.helper 2" in st
    assert "  local definition Erdos.helper : Nat := 2" in st and "  local theorem Erdos.level1 : True := -" in st
    assert st.index("local definition Erdos.Statement") > st.index(f"{B} : ")

def test_local_constant_without_its_local_def_is_checker():
    body = A_RECS + B_RECS.replace(B_CONSTS, f"Erdos.Statement@{LOCAL_MOD}")
    v = bv(with_check(body))
    assert v.build_verdict == "fail:checker" and "Erdos.Statement" in v.detail

@pytest.mark.parametrize("c", ["Nat.Pr\u0456me", "Nat.\u00abPr\u0456me\u00bb", "Nat.\u00abPrime\u00bb", "Nat.Prime\u200b"])
def test_non_ascii_submission_local_constant_is_payload(c):
    body = A_RECS + B_RECS.replace(B_CONSTS, f"{c}@{LOCAL_MOD}") + local_def(c)
    v = bv(with_check(body))
    assert v.build_verdict == "fail:payload" and "ASCII" in v.detail
    # a level-1 local definition (not in any theorem's consts) is checked too
    v = bv(with_check(A_RECS + B_RECS + local_def(c)))
    assert v.build_verdict == "fail:payload"

def test_mathlib_constants_may_be_non_ascii_and_private_local_names_are_ascii():
    priv = "_private.OpenProblems.Sub.S3f9a1b2c4d5e.Erdos.0.Erdos.aux"
    body = A_RECS + B_RECS.replace(B_CONSTS, f"{B_CONSTS}, Nat.\u00abterm_!\u00bb@Mathlib.Data.Nat.Factorial.Basic, "
                                              f"Real.\u03c0x@Mathlib.Analysis.Foo, {priv}@{LOCAL_MOD}") + local_def(priv)
    v = bv(with_check(body))
    assert v.build_verdict == "pass", v.detail

def test_local_def_records_are_unique_and_well_formed():
    base = A_RECS + B_RECS
    assert bv(with_check(base + local_def("X.y") + local_def("X.y"))).build_verdict == "fail:checker"
    for rest in ("lemma : Prop := True", "definition : Prop", "definition Prop := True", "", "definition : := True"):
        v = bv(with_check(base + (f"KOGAION_LOCAL_DEF X.y :: {rest}\n" if rest else "KOGAION_LOCAL_DEF X.y ::\n")))
        assert v.build_verdict == "fail:checker", rest
    assert bv(with_check(base + local_def("X.y", "definition unsafe : Nat := 1"))).build_verdict == "pass"

def test_local_modules_must_share_one_tag():
    body = A_RECS.replace("True@Init.Prelude", "X.a@OpenProblems.Sub.S1.Foo") + B_RECS.replace(B_CONSTS, "X.b@OpenProblems.Sub.S2.Foo")
    body += local_def("X.a") + local_def("X.b")
    v = bv(with_check(body))
    assert v.build_verdict == "fail:checker" and "tag" in v.detail

def test_local_def_outside_the_check_window_is_conflict():
    out = PRE.replace("Build completed successfully.", "KOGAION_LOCAL_DEF X.y :: definition : Prop := True") + CHECK
    assert bv(out).build_verdict == "fail:checker"

def test_too_many_local_definitions_error_is_checker():
    v = bv(with_check(A_RECS + "KOGAION_ERROR too many local definitions\n", code=3))
    assert v.build_verdict == "fail:checker" and "too many local definitions" in v.detail

# ---- fix round 2: LOCAL_DEF cut/pp-failure detection, tolerant record-name parsing ----

def test_local_def_cut_before_walrus_is_checker_with_a_clear_detail():
    # a LOCAL_DEF line cut (by the Lean-side 20,000-char clip) before it ever reaches " := " is an incomplete
    # record, not generic malformance
    body = A_RECS + B_RECS + f"KOGAION_LOCAL_DEF Erdos.Statement :: definition : Nat{CUT_MARK}\n"
    v = bv(with_check(body))
    assert v.build_verdict == "fail:checker" and "cut" in v.detail

def test_local_def_pretty_print_failure_placeholder_is_checker():
    ph = "<failed to pretty print expression (use 'set_option pp.rawOnError true' for raw representation)>"
    for rest in (f"definition : {ph} := True", f"definition : Nat := {ph}"):
        v = bv(with_check(A_RECS + B_RECS + local_def("Erdos.Statement", rest)))
        assert v.build_verdict == "fail:checker" and "pretty print" in v.detail, rest

def test_local_def_name_with_space_in_guillemets_is_payload():
    # «has space» cannot be captured by a bare \S+ name pattern; it must still parse and then fail LOCAL_NAME
    name = "«has space»"
    body = A_RECS + B_RECS.replace(B_CONSTS, f"{B_CONSTS}, {name}@{LOCAL_MOD}") + local_def(name)
    v = bv(with_check(body))
    assert v.build_verdict == "fail:payload" and "ASCII" in v.detail

def test_local_def_name_with_macro_scope_marker_is_not_a_parse_failure():
    # an unusual (but space-free) name must still parse as a complete record, not be rejected as malformed
    name = "foo.«_@».Mathlib.Tactic.Ring._hyg.42"
    r = parse_records(A_RECS + B_RECS + local_def(name), M["theorems"])
    assert r.local_defs[name] == "definition : Prop := True"

def test_lean_checker_source_never_cuts_raw_and_records_provenance():
    src = LEAN_SRC.read_text(encoding="utf-8")
    assert re.search(r'record "KOGAION_TYPE_RAW" .*\(cut := false\)', src)
    assert "getUsedConstants" in src and "getModuleIdxFor?" in src
    assert re.search(r"def maxLocalDefs : Nat := 50\b", src) and "too many local definitions" in src
    assert "`OpenProblems.Sub" in src

# ---- final review: provenance bound to this job's tag ----

def test_local_modules_must_carry_this_jobs_tag_when_given():
    body = A_RECS + B_RECS.replace(B_CONSTS, f"Erdos.Statement@{LOCAL_MOD}") + local_def("Erdos.Statement")
    ex = ExecResult(0, with_check(body), False)
    assert decide(M, ex, 1800, tag="S3f9a1b2c4d5e").build_verdict == "pass"
    assert decide(M, ex, 1800).build_verdict == "pass"                     # no tag: the one-tag rule only
    v = decide(M, ex, 1800, tag="S000000000000")
    assert v.build_verdict == "fail:checker" and "S3f9a1b2c4d5e" in v.detail and "S000000000000" in v.detail
