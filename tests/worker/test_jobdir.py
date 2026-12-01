import os, re
import pytest
import subprocess
from worker.jobdir import (job_tag, module_of, resolve_import, rewrite_imports, umbrella, run_script, write_job_dir, RewriteError, DOTTED_NAME,
                           checker_argv, BOM)
from worker.extractor import PayloadError
from tests.worker.conftest import ROOT

SID = "3f9a1b2c-4d5e-4f60-8a71-9b82c93d04e5"

def test_tag_is_a_lean_identifier():
    assert job_tag(SID) == "S3f9a1b2c4d5e" and re.fullmatch(r"S[0-9a-f]{12}", job_tag(SID))

def test_module_of_and_bad_segments():
    assert module_of("lean/CTLNSources.lean") == "CTLNSources"
    assert module_of("lean/HypercubeFactorization/Data10.lean") == "HypercubeFactorization.Data10"
    with pytest.raises(PayloadError):
        module_of("lean/bad-name.lean")

def test_resolve_import_exact_suffix_external_and_unresolved():
    local = {"CTLNSources", "HypercubeFactorization.LowerBound"}
    assert resolve_import("CTLNSources", "S1", local) == "OpenProblems.Sub.S1.CTLNSources"
    assert resolve_import("OpenProblems.HypercubeFactorization.LowerBound", "S1", local) == "OpenProblems.Sub.S1.HypercubeFactorization.LowerBound"
    assert resolve_import("Mathlib.Data.Nat.Basic", "S1", local) is None and resolve_import("Mathlib", "S1", local) is None
    with pytest.raises(RewriteError, match="unresolved import SomeOtherLib.Foo"):
        resolve_import("SomeOtherLib.Foo", "S1", local)

def test_rewrite_imports_only_touches_import_lines():
    src = "import Mathlib\nimport OpenProblems.HypercubeFactorization.LowerBound\n\n/-! import is a word here -/\ntheorem t : True := trivial\n"
    out = rewrite_imports(src, "S1", {"HypercubeFactorization.LowerBound"})
    assert out.splitlines()[1] == "import OpenProblems.Sub.S1.HypercubeFactorization.LowerBound"
    assert out.splitlines()[0] == "import Mathlib" and "theorem t : True := trivial" in out

def test_umbrella_and_run_script():
    assert umbrella("S1", {"Z", "A.B"}) == "import OpenProblems.Sub.S1.A.B\nimport OpenProblems.Sub.S1.Z\n"
    sh = run_script("S1", {"A.B"}, ["A.b", "C.d"])
    assert "lake build OpenProblems.Sub.S1" in sh and "/deps/lean4checker OpenProblems.Sub.S1 OpenProblems.Sub.S1.A.B" in sh
    assert 'lake env /deps/kogaion_check OpenProblems.Sub.S1 "A.b" "C.d" 2>&1' in sh
    assert "Check" not in sh.replace("KOGAION_STEP check", "").replace("KOGAION_EXIT check", "")
    assert sh.count("KOGAION_EXIT") == 3 and "ln -s /deps/packages .lake/packages" in sh

def test_write_job_dir_copies_pins_and_lays_out_modules(tmp_path):
    files = {"lean/Foo.lean": "import Mathlib\nimport Bar.Baz\ntheorem Foo.t : True := trivial\n", "lean/Bar/Baz.lean": "import Mathlib\n"}
    d = write_job_dir(tmp_path, "S1", files, ["Foo.t"], ROOT / "lean" / "OpenProblems")
    assert (d / "lakefile.toml").read_text() == (ROOT / "lean/OpenProblems/lakefile.toml").read_text()
    assert (d / "lean-toolchain").read_text().strip() == "leanprover/lean4:v4.37.0-rc1"
    assert (d / "OpenProblems/Sub/S1/Foo.lean").read_text().splitlines()[1] == "import OpenProblems.Sub.S1.Bar.Baz"
    assert (d / "OpenProblems/Sub/S1/Bar/Baz.lean").exists() and (d / "OpenProblems/Sub/S1.lean").exists()
    assert not (d / "CheckS1.lean").exists() and (d / "run.sh").exists()
    assert '/deps/kogaion_check OpenProblems.Sub.S1 "Foo.t" 2>&1' in (d / "run.sh").read_text()
    assert oct(os.stat(d / "run.sh").st_mode & 0o777) == "0o644" and oct(os.stat(d / "OpenProblems").st_mode & 0o777) == "0o755"
    with pytest.raises(RewriteError):
        write_job_dir(tmp_path, "S2", {"lean/Foo.lean": "import Nope.X\n"}, ["Foo.t"], ROOT / "lean" / "OpenProblems")

# ---- security tests (beyond the brief) ----

LEAN_ROOT = ROOT / "lean" / "OpenProblems"

def test_job_tag_rejects_non_uuid():
    with pytest.raises(ValueError):
        job_tag("../../etc/passwd")

def test_rewrite_only_in_header_not_later_comments_or_strings():
    src = ("-- leading comment\n/- block /- nested -/ import Evil.A -/\nimport Mathlib\nimport Foo\n\n"
           "theorem t : True := trivial\n/-\nimport Foo\nimport Evil.B\n-/\ndef s := \"\nimport Evil.C\n\"\n")
    out = rewrite_imports(src, "S1", {"Foo"})
    assert out.count("import OpenProblems.Sub.S1.Foo") == 1
    tail = out.split("theorem t", 1)[1]
    assert "\nimport Foo\n" in tail and "import Evil.B" in tail and "import Evil.C" in tail
    assert "import Evil.A -/" in out  # the commented-out header import is left alone

@pytest.mark.parametrize("name", ["OpenProblems.Secret", "Lake", "Lake.Config", "OpenProblems", "IO", "OpenProblems.Sub.S1.Foo"])
def test_rewrite_rejects_non_local_non_external_roots(name):
    with pytest.raises(RewriteError):
        rewrite_imports(f"import Mathlib\nimport {name}\n", "S1", {"Foo"})

def test_rewrite_is_applied_exactly_once_per_import():
    out = rewrite_imports("import Foo\nimport OpenProblems.Foo\nimport Bar.Foo\n", "S1", {"Foo", "Bar.Foo"})
    assert out == "import OpenProblems.Sub.S1.Foo\nimport OpenProblems.Sub.S1.Foo\nimport OpenProblems.Sub.S1.Bar.Foo\n"
    assert all(line.count("OpenProblems.Sub.S1.") == 1 for line in out.splitlines())
    with pytest.raises(RewriteError):   # already-rewritten names are not re-resolved into OpenProblems.Sub.S1.OpenProblems...
        rewrite_imports(out, "S1", {"Foo", "Bar.Foo"})

def test_rewrite_leaves_open_and_namespace_alone():
    src = "import Foo\nopen Foo\nnamespace Foo\nopen OpenProblems.Secret in\nend Foo\n"
    out = rewrite_imports(src, "S1", {"Foo"})
    assert out.splitlines()[1:] == ["open Foo", "namespace Foo", "open OpenProblems.Secret in", "end Foo"]

@pytest.mark.parametrize("src", ["prelude\nimport Init.Core\n", "module\nprelude\nimport Init.Core\n",
                                 "import Mathlib /- x\n-/\n", "import Mathlib.«X»\n",
                                 "import Mathlib\nmodule\n", "module\nmodule\nimport Mathlib\n",
                                 "module\nimport Mathlib\nmodule\nimport Foo\n",
                                 "meta public import Mathlib\n", "public\nimport Mathlib\n", "private public import Mathlib\n",
                                 "public import Mathlib Foo\n", "import all\n", "public import Lake\n",
                                 "module\npublic import /- c -/ Mathlib\n",
                                 # Lean treats comments as whitespace between the modifiers and `import`
                                 "module\npublic /- c -/ import Lake\n", "module\npublic -- c\n import Lake\n",
                                 "public /- x -/ meta import Evil.Mod\n", "public meta /- c -/ import Foo\n",
                                 "module\nprivate\n\n  meta\timport Lake\n", "meta /- c -/ public import Lake\n",
                                 "import Foo\npublic -- c\nimport Lake\n", "module\nmeta -- c\nimport all Lake\n"])
def test_rewrite_fails_closed_on_unsupported_header_forms(src):
    with pytest.raises(RewriteError):
        rewrite_imports(src, "S1", {"Foo"})

def test_modifier_keywords_starting_ordinary_commands_end_the_header():
    # `public`/`private`/`meta` also start ordinary commands; only a run of them that reaches `import` is an import
    src = "module\npublic import Foo\n\npublic /- c -/ theorem t : True := trivial\nprivate -- c\n def x := 1\nmeta def y := 2\n"
    out = rewrite_imports(src, "S1", {"Foo"})
    assert out == src.replace("import Foo", "import OpenProblems.Sub.S1.Foo")

def test_doc_comments_before_imports_are_skipped_like_comments():
    # The scan skips `/-! ... -/` (and `/-- ... -/`) like any block comment and keeps rewriting the imports after it.
    # Lean may instead end the header at a doc comment, making any later `import` a parse error; either way no import
    # reaches the build unrewritten.
    assert rewrite_imports("/-! doc -/\nimport Foo\n", "S1", {"Foo"}) == "/-! doc -/\nimport OpenProblems.Sub.S1.Foo\n"
    assert rewrite_imports("/-- doc -/\nmodule\npublic import Foo\n", "S1", {"Foo"}) == \
        "/-- doc -/\nmodule\npublic import OpenProblems.Sub.S1.Foo\n"
    with pytest.raises(RewriteError):
        rewrite_imports("/-! doc -/\nimport Lake\n", "S1", {"Foo"})

def test_rewrite_allows_trailing_line_comment():
    assert rewrite_imports("import Foo -- ours\n", "S1", {"Foo"}) == "import OpenProblems.Sub.S1.Foo\n"

@pytest.mark.parametrize("rel", ["lean/a-b.lean", "lean/1A.lean", "lean/A/../B.lean", "lean/Ä.lean", "lean/A\n.lean",
                                 "lean/A.B.lean", "src/A.lean", "lean/A.txt", "lean/.lean", "lean//A.lean"])
def test_module_of_rejects_non_identifier_segments(rel):
    with pytest.raises(PayloadError):
        module_of(rel)

@pytest.mark.parametrize("bad", ["Foo.t\n#eval 1", "Fоo.t", "Foo..t", ".Foo", "Foo t", "Foo.t ", "", "Foo.«t»", "Foo.t\n",
                                 "Foo.!t", "?x", "Foo.t;rm", "Foo.t$(x)", "Foo.t`x`", "Foo.t*"])
def test_run_script_refuses_non_ascii_dotted_identifiers(bad):
    assert not DOTTED_NAME.fullmatch(bad)
    with pytest.raises(PayloadError):
        run_script("S1", {"A"}, ["Ok.name", bad])

@pytest.mark.parametrize("good", ["Foo.t'_2", "Foo.t!", "Nat.lt_irrefl?", "x", "_a.b_'!?"])
def test_names_accept_primes_bang_question_underscore(good):
    assert DOTTED_NAME.fullmatch(good)
    assert f' "{good}" 2>&1' in run_script("S1", {"A"}, ["Ok.name", good])

def test_duplicate_manifest_names_are_rejected(tmp_path):
    with pytest.raises(PayloadError, match="duplicate"):
        run_script("S1", {"A"}, ["Foo.t", "Bar.u", "Foo.t"])
    with pytest.raises(PayloadError, match="duplicate"):
        write_job_dir(tmp_path, "S1", {"lean/Foo.lean": "import Mathlib\n"}, ["Foo.t", "Foo.t"], LEAN_ROOT)
    assert not any(tmp_path.iterdir())

def test_import_names_stay_strict_identifiers():
    # `!`/`?` are allowed in theorem names, not in module names
    with pytest.raises(RewriteError):
        rewrite_imports("import Mathlib.Foo!\n", "S1", {"Foo"})

def test_bom_is_stripped_before_the_header_scan():
    out = rewrite_imports("\ufeffimport Foo\nimport Mathlib\n", "S1", {"Foo"})
    assert out == "import OpenProblems.Sub.S1.Foo\nimport Mathlib\n"
    with pytest.raises(RewriteError):
        rewrite_imports("\ufeffimport Lake\n", "S1", {"Foo"})
    with pytest.raises(RewriteError):
        rewrite_imports("\ufeff\n  -- c\nimport Lake\n", "S1", {"Foo"})

@pytest.mark.parametrize("src", ["\ufeff\ufeffimport Lake\n", "\u200bimport Lake\n", "\n\n\u200bimport Lake\n", "αimport Lake\n",
                                 "\u2060import Lake\n", " \ufeffimport Lake\n"])
def test_first_non_whitespace_character_must_be_ascii(src):
    with pytest.raises(RewriteError, match="ASCII"):
        rewrite_imports(src, "S1", {"Foo"})

def test_run_script_markers_start_on_a_fresh_line():
    lines = run_script("S1", {"A"}, ["Foo.t"]).splitlines()
    marks = [i for i, l in enumerate(lines) if "KOGAION_" in l and l.lstrip().startswith("echo")]
    assert len(marks) == 6
    for i in marks:
        assert lines[i - 1].strip() == "printf '\\n'", lines[i - 1]

def test_run_script_env_and_infrastructure_exit_code():
    sh = run_script("S1", {"A"}, ["Foo.t"])
    assert "export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=safe.directory GIT_CONFIG_VALUE_0='*'" in sh
    assert "exit 70" in sh and "70" in sh.split("exit 70")[0]   # documented before first use
    assert "LEAN_ABORT_ON_PANIC=1 lake env /deps/kogaion_check" in sh

def test_run_script_checks_in_a_fresh_dir_after_killing_leftovers():
    sh = run_script("S1", {"A.B"}, ["Foo.t"])
    step = sh.index('echo "KOGAION_STEP checker"')
    kill, fresh = sh.index("kill -9 -1"), sh.index("\nfresh_check_dir 2>&1\n")
    assert sh.index("rm -rf /work/check") < step   # defined before use, called only after the kill
    l4c, kc = sh.index("lake env /deps/lean4checker"), sh.index("lake env /deps/kogaion_check")
    assert step < kill < fresh < l4c < kc
    # only the submission's module oleans are carried over, regular files only, plus worker-owned pins
    for mod in ("OpenProblems/Sub/S1.olean", "OpenProblems/Sub/S1/A/B.olean"):
        assert f"/work/proj/.lake/build/lib/lean/{mod}" in sh and f"/work/check/.lake/build/lib/lean/{mod}" in sh
    assert "cp /job/lakefile.toml /job/lake-manifest.json /job/lean-toolchain /work/check/" in sh
    assert "ln -s /deps/packages /work/check/.lake/packages" in sh and "cd /work/check" in sh
    fn = sh[sh.index("fresh_check_dir() {"):sh.index("\n}\n", sh.index("fresh_check_dir() {"))]
    assert "cp -r" not in fn and "cp -R" not in fn and fn.count("[ ! -L /work/proj/") == 6

def test_run_script_shape():
    sh = run_script("S1", {"A"}, ["Foo.t"])
    assert "set -u" in sh and "set -e" not in sh
    order = [sh.index(s) for s in ("KOGAION_STEP build", "lake build OpenProblems.Sub.S1", "KOGAION_EXIT build",
                                     "KOGAION_STEP checker", "lake env /deps/lean4checker", "KOGAION_EXIT checker",
                                     'KOGAION_STEP check"', "/deps/kogaion_check OpenProblems.Sub.S1 \"Foo.t\"", "KOGAION_EXIT check ")]
    assert order == sorted(order)
    # a non-zero step stops the script right after its exit marker
    assert sh.count('|| exit 0') == 2

def test_write_job_dir_only_takes_rewritten_lean_sources(tmp_path):
    files = {"lean/Foo.lean": "import Mathlib\ntheorem Foo.t : True := trivial\n",
             "lakefile.toml": "evil", "lake-manifest.json": "evil", "lean-toolchain": "evil",
             "lean/lakefile.toml": "evil", "lean/lean-toolchain": "evil", "README.md": "x", "lean/notes.txt": "x"}
    d = write_job_dir(tmp_path / "jobs", "S1", files, ["Foo.t"], LEAN_ROOT)
    assert d == tmp_path / "jobs" / "S1"
    got = sorted(str(p.relative_to(d)) for p in d.rglob("*") if p.is_file())
    assert got == sorted(["lakefile.toml", "lake-manifest.json", "lean-toolchain", "OpenProblems/Sub/S1/Foo.lean",
                          "OpenProblems/Sub/S1.lean", "run.sh"])
    for pin in ("lakefile.toml", "lake-manifest.json", "lean-toolchain"):
        assert (d / pin).read_bytes() == (LEAN_ROOT / pin).read_bytes()
    assert sorted(p.name for p in tmp_path.iterdir()) == ["jobs"]
    for p in d.rglob("*"):
        assert os.stat(p).st_mode & 0o777 == (0o755 if p.is_dir() else 0o644)
    assert os.stat(d).st_mode & 0o777 == 0o755

def test_write_job_dir_refuses_existing_tag_dir(tmp_path):
    (tmp_path / "S1").mkdir()
    (tmp_path / "S1" / "keep").write_text("x")
    with pytest.raises(FileExistsError):
        write_job_dir(tmp_path, "S1", {"lean/Foo.lean": "import Mathlib\n"}, ["Foo.t"], LEAN_ROOT)
    assert (tmp_path / "S1" / "keep").read_text() == "x"

@pytest.mark.parametrize("tag", ["../S1", "S1/x", "Sx-1", "", "s1"])
def test_write_job_dir_rejects_bad_tags(tmp_path, tag):
    with pytest.raises(ValueError):
        write_job_dir(tmp_path, tag, {"lean/Foo.lean": "import Mathlib\n"}, ["Foo.t"], LEAN_ROOT)

def test_write_job_dir_rejects_empty_payload_and_bad_names(tmp_path):
    with pytest.raises(PayloadError):
        write_job_dir(tmp_path, "S1", {"README.md": "x"}, ["Foo.t"], LEAN_ROOT)
    with pytest.raises(PayloadError):
        write_job_dir(tmp_path, "S2", {"lean/Foo.lean": "import Mathlib\n"}, ["Foo.t\n#eval 1"], LEAN_ROOT)
    with pytest.raises(PayloadError):
        write_job_dir(tmp_path, "S3", {"lean/Foo.lean": "import Mathlib\n"}, [], LEAN_ROOT)
    assert not any(tmp_path.iterdir())

def test_lakefile_lib_root_covers_sub_modules():
    # the pinned lakefile declares lean_lib OpenProblems with the default roots = ["OpenProblems"], which makes every
    # OpenProblems.* module (including OpenProblems.Sub.<tag>.*) local to that lib, so the copied lakefile suffices
    text = (LEAN_ROOT / "lakefile.toml").read_text()
    lib = text.split("[[lean_lib]]", 1)[1]
    assert 'name = "OpenProblems"' in lib and "roots" not in lib and "globs" not in lib

# ---- fix round: quoted names, argv, infrastructure reasons ----

def test_dotted_name_cannot_contain_shell_specials_inside_double_quotes():
    for ch in '$`\\"':
        assert not DOTTED_NAME.fullmatch(f"Foo.t{ch}") and not DOTTED_NAME.fullmatch(f"Foo{ch}.t")
    # nothing DOTTED_NAME accepts is special inside "...": no printable ASCII char it allows is $ ` \\ "
    assert not (set('$`\\"') & {c for c in map(chr, range(32, 127)) if DOTTED_NAME.fullmatch("a" + c)})

NAMES = ["foo'", "bar!", "baz?", "Ns.qux'_2"]

def test_run_script_with_primed_bang_question_names_is_valid_sh(tmp_path):
    p = tmp_path / "run.sh"
    p.write_text(run_script("S1", {"A"}, NAMES))
    r = subprocess.run(["sh", "-n", str(p)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr

def test_checker_argv_is_exactly_the_module_and_the_names(tmp_path):
    stub = tmp_path / "stub.sh"
    stub.write_text("#!/bin/sh\nprintf '%s\\n' \"$@\"\n")
    stub.chmod(0o755)
    (tmp_path / "bazz").write_text("")   # `baz?` would glob to this if unquoted
    (tmp_path / "foo'x").write_text("")
    sh = run_script("S1", {"A"}, NAMES)
    line = next(l for l in sh.splitlines() if "lake env /deps/kogaion_check" in l)
    assert line == f"LEAN_ABORT_ON_PANIC=1 lake env /deps/kogaion_check {checker_argv('S1', NAMES)} 2>&1"
    cmd = line.replace("lake env /deps/kogaion_check", str(stub))
    r = subprocess.run(["sh", "-c", cmd], capture_output=True, text=True, cwd=tmp_path)
    assert r.returncode == 0, r.stderr
    assert r.stdout.splitlines() == ["OpenProblems.Sub.S1"] + NAMES

def test_fresh_check_dir_failures_after_build_are_fail_checker_not_infrastructure():
    sh = run_script("S1", {"A.B"}, ["Foo.t"])
    assert "fresh_check_dir 2>/dev/null" not in sh
    assert "2>/dev/null &&" not in sh
    step = sh.index('echo "KOGAION_STEP checker"')
    after = sh[step + len("echo \"KOGAION_STEP checker\""):sh.index('echo "KOGAION_EXIT checker')]
    # a hostile build can make any /work write fail (ENOSPC, a killed-too-late process holding a file open); once the
    # build itself exited 0, every failure here is the submission's doing: fail:checker (c=1), never infrastructure.
    assert "exit 70" not in after
    reasons = re.findall(r'echo "([^"]*)"', after)
    assert reasons and all("KOGAION_" not in r for r in reasons)
    assert "c=1" in after
    fn = sh[sh.index("fresh_check_dir() {"):sh.index("\n}\n", sh.index("fresh_check_dir() {"))]
    assert "return 1" not in fn   # uniform: every fresh_check_dir failure is `return 2`, not infrastructure's `1`
    # mkdir+cp pins+ln (3) + per module (2 modules): .olean check+copy (2) and .olean.server/.private check+copy (4); cd (1)
    assert fn.count("return 2") == 16

def test_bom_constant_is_an_escape_not_a_literal():
    assert BOM == "\ufeff"
    src = (ROOT / "worker" / "jobdir.py").read_text(encoding="utf-8")
    assert "\ufeff" not in src

def test_missing_deps_are_infrastructure_before_the_build(tmp_path):
    sh = run_script("S1", {"A"}, ["Foo.t"])
    build = sh.index('echo "KOGAION_STEP build"')
    pre = sh[:build]
    for exe in ("/deps/toolchain/bin/lake", "/deps/toolchain/bin/lean", "/deps/lean4checker", "/deps/kogaion_check"):
        assert f"[ -x {exe} ]" in pre and f"[ -f {exe} ]" in pre, exe
    assert "[ -d /deps/packages ]" in pre
    check = next(l for l in pre.splitlines() if "[ -d /deps/packages ]" in l)
    assert check.endswith("exit 70; }") and "KOGAION_" not in check and 'echo "' in check
    # the rendered check really fails (70, with a reason) when /deps is absent
    r = subprocess.run(["sh", "-c", check], capture_output=True, text=True, cwd=tmp_path)
    assert r.returncode == 70 and r.stdout.strip() and "KOGAION_" not in r.stdout

def test_module_system_header_kept_and_local_names_rewritten():
    src = "module\n\npublic import Mathlib.X\npublic import Local\n\n@[expose] public noncomputable section\nend\n"
    out = rewrite_imports(src, "S1", {"Local"})
    assert out == ("module\n\npublic import Mathlib.X\npublic import OpenProblems.Sub.S1.Local\n\n"
                   "@[expose] public noncomputable section\nend\n")

@pytest.mark.parametrize("line,expected", [
    ("public meta import Local", "public meta import OpenProblems.Sub.S1.Local"),
    ("meta import Mathlib.Tactic", "meta import Mathlib.Tactic"),
    ("import all Local", "import all OpenProblems.Sub.S1.Local"),
    ("public import all Mathlib.X", "public import all Mathlib.X"),
    ("private import Local", "private import OpenProblems.Sub.S1.Local"),
    ("private meta import all OpenProblems.Local", "private meta import all OpenProblems.Sub.S1.Local"),
    ("public import Local -- why", "public import OpenProblems.Sub.S1.Local"),
])
def test_module_system_import_modifiers_preserved(line, expected):
    assert rewrite_imports(f"module\n{line}\n", "S1", {"Local"}) == f"module\n{expected}\n"
    assert rewrite_imports(f"{line}\n", "S1", {"Local"}) == f"{expected}\n"   # mixed files: lake build decides

def test_module_after_comments_and_bom_rules_unchanged():
    out = rewrite_imports("\ufeff/- (c) -/\n-- note\nmodule\npublic import Local\n", "S1", {"Local"})
    assert out == "/- (c) -/\n-- note\nmodule\npublic import OpenProblems.Sub.S1.Local\n"
    with pytest.raises(RewriteError):
        rewrite_imports("\u200bmodule\npublic import Local\n", "S1", {"Local"})
    with pytest.raises(RewriteError):
        rewrite_imports("module\npublic import Unknown.Thing\n", "S1", {"Local"})

LATTICE_HEADER = """/-
Copyright (c) 2019 Reid Barton, Johan Commelin, Jesse Michael Han, Chris Hughes, Robert Y. Lewis,
Patrick Massot. All rights reserved.
Released under Apache 2.0 license as described in the file LICENSE.
Authors: Reid Barton, Johan Commelin, Jesse Michael Han, Chris Hughes, Robert Y. Lewis,
  Patrick Massot
-/
module

public import Mathlib.Analysis.Normed.Module.Basic
public import Mathlib.Analysis.Real.Sqrt
public import Mathlib.LinearAlgebra.Dual.Lemmas
"""

def test_lattice_sensitivity_archive_header_rewrites():
    src = LATTICE_HEADER + "\n@[expose] public noncomputable section\n"
    assert rewrite_imports(src, "S1", {"LatticeSensitivity.HuangArchive"}) == src

def test_fresh_check_dir_carries_module_system_olean_parts():
    # a `module` file compiles to .olean, .olean.server and .olean.private; lean4checker needs all three
    sh = run_script("S1", {"A.B"}, ["Foo.t"])
    fn = sh[sh.index("fresh_check_dir() {"):sh.index("\n}\n", sh.index("fresh_check_dir() {"))]
    for mod in ("OpenProblems/Sub/S1", "OpenProblems/Sub/S1/A/B"):
        for ext in (".olean", ".olean.server", ".olean.private"):
            src, dst = f"/work/proj/.lake/build/lib/lean/{mod}{ext}", f"/work/check/.lake/build/lib/lean/{mod}{ext}"
            assert f"[ -f {src} ] && [ ! -L {src} ] || return 2" in fn, (mod, ext)
            assert f"cp {src} {dst} || return 2" in fn, (mod, ext)
    assert ".ilean" not in fn and ".c\n" not in fn and ".trace" not in fn

def _fresh_check_dir_in(tmp_path, sh):
    """Run the rendered fresh_check_dir with /work, /job and /deps relocated under tmp_path."""
    fn = sh[sh.index("fresh_check_dir() {"):sh.index("\n}\n", sh.index("fresh_check_dir() {")) + 3]
    for d in ("/work/", "/job/", "/deps/"):
        fn = fn.replace(d, f"{tmp_path}{d}")
    (tmp_path / "job").mkdir(); (tmp_path / "deps" / "packages").mkdir(parents=True)
    for f in ("lakefile.toml", "lake-manifest.json", "lean-toolchain"):
        (tmp_path / "job" / f).write_text("pin")
    return subprocess.run(["sh", "-c", fn + "fresh_check_dir"], capture_output=True, text=True, cwd=tmp_path)

@pytest.mark.parametrize("variant", ["module", "plain", "symlink_olean", "symlink_server", "symlink_private",
                                     "missing_olean"])
def test_fresh_check_dir_copies_module_parts_and_refuses_symlinks(tmp_path, variant):
    sh = run_script("S1", set(), ["Foo.t"])
    lib = tmp_path / "work" / "proj" / ".lake" / "build" / "lib" / "lean" / "OpenProblems" / "Sub"
    lib.mkdir(parents=True)
    target = tmp_path / "elsewhere"; target.write_text("x")
    parts = {".olean": "o", ".olean.server": "s", ".olean.private": "p"}
    if variant == "plain":
        parts = {".olean": "o"}
    if variant == "missing_olean":
        parts = {".olean.server": "s", ".olean.private": "p"}
    for ext, body in parts.items():
        p = lib / f"S1{ext}"
        if variant == "symlink_" + ext.rsplit(".", 1)[-1]:
            p.symlink_to(target)
        else:
            p.write_text(body)
    (lib / "S1.ilean").write_text("not carried")
    r = _fresh_check_dir_in(tmp_path, sh)
    out = tmp_path / "work" / "check" / ".lake" / "build" / "lib" / "lean" / "OpenProblems" / "Sub"
    if variant in ("module", "plain"):
        assert r.returncode == 0, r.stderr
        assert sorted(p.name for p in out.iterdir()) == sorted(f"S1{e}" for e in parts)
        for ext, body in parts.items():
            assert (out / f"S1{ext}").read_text() == body and not (out / f"S1{ext}").is_symlink()
    else:
        assert r.returncode == 2, (variant, r.stdout, r.stderr)
        assert not out.exists() or all(not p.is_symlink() for p in out.iterdir())
