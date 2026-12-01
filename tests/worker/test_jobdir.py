import os, re
import pytest
from worker.jobdir import (job_tag, module_of, resolve_import, rewrite_imports, check_file, umbrella, run_script, write_job_dir, RewriteError)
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

def test_check_file_umbrella_and_run_script():
    assert check_file("S1", ["A.b", "C.d"]) == "import OpenProblems.Sub.S1\n\n#check @A.b\n#print axioms A.b\n\n#check @C.d\n#print axioms C.d\n"
    assert umbrella("S1", {"Z", "A.B"}) == "import OpenProblems.Sub.S1.A.B\nimport OpenProblems.Sub.S1.Z\n"
    sh = run_script("S1", {"A.B"})
    assert "lake build OpenProblems.Sub.S1" in sh and "/deps/lean4checker OpenProblems.Sub.S1 OpenProblems.Sub.S1.A.B" in sh
    assert "lake env lean CheckS1.lean" in sh and sh.count("KOGAION_EXIT") == 3 and "ln -s /deps/packages .lake/packages" in sh

def test_write_job_dir_copies_pins_and_lays_out_modules(tmp_path):
    files = {"lean/Foo.lean": "import Mathlib\nimport Bar.Baz\ntheorem Foo.t : True := trivial\n", "lean/Bar/Baz.lean": "import Mathlib\n"}
    d = write_job_dir(tmp_path, "S1", files, ["Foo.t"], ROOT / "lean" / "OpenProblems")
    assert (d / "lakefile.toml").read_text() == (ROOT / "lean/OpenProblems/lakefile.toml").read_text()
    assert (d / "lean-toolchain").read_text().strip() == "leanprover/lean4:v4.37.0-rc1"
    assert (d / "OpenProblems/Sub/S1/Foo.lean").read_text().splitlines()[1] == "import OpenProblems.Sub.S1.Bar.Baz"
    assert (d / "OpenProblems/Sub/S1/Bar/Baz.lean").exists() and (d / "OpenProblems/Sub/S1.lean").exists()
    assert (d / "CheckS1.lean").exists() and (d / "run.sh").exists()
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

@pytest.mark.parametrize("src", ["module\nimport Mathlib\n", "prelude\nimport Init.Core\n", "import all Mathlib\n",
                                 "import Mathlib /- x\n-/\n", "import Mathlib.«X»\n", "public import Mathlib\n"])
def test_rewrite_fails_closed_on_unsupported_header_forms(src):
    with pytest.raises(RewriteError):
        rewrite_imports(src, "S1", {"Foo"})

def test_rewrite_allows_trailing_line_comment():
    assert rewrite_imports("import Foo -- ours\n", "S1", {"Foo"}) == "import OpenProblems.Sub.S1.Foo\n"

@pytest.mark.parametrize("rel", ["lean/a-b.lean", "lean/1A.lean", "lean/A/../B.lean", "lean/Ä.lean", "lean/A\n.lean",
                                 "lean/A.B.lean", "src/A.lean", "lean/A.txt", "lean/.lean", "lean//A.lean"])
def test_module_of_rejects_non_identifier_segments(rel):
    with pytest.raises(PayloadError):
        module_of(rel)

@pytest.mark.parametrize("bad", ["Foo.t\n#eval 1", "Fоo.t", "Foo..t", ".Foo", "Foo t", "Foo.t ", "", "Foo.«t»", "Foo.t\n"])
def test_check_file_refuses_non_ascii_dotted_identifiers(bad):
    with pytest.raises(PayloadError):
        check_file("S1", ["Ok.name", bad])

def test_check_file_accepts_primes_and_underscores():
    assert "#check @Foo.t'_2\n#print axioms Foo.t'_2\n" in check_file("S1", ["Foo.t'_2"])

def test_run_script_shape():
    sh = run_script("S1", {"A"})
    assert "set -u" in sh and "set -e" not in sh
    order = [sh.index(s) for s in ("KOGAION_STEP build", "lake build OpenProblems.Sub.S1", "KOGAION_EXIT build",
                                     "KOGAION_STEP checker", "/deps/lean4checker", "KOGAION_EXIT checker",
                                     'KOGAION_STEP check"', "lake env lean CheckS1.lean", "KOGAION_EXIT check ")]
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
                          "OpenProblems/Sub/S1.lean", "CheckS1.lean", "run.sh"])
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
