"""The archive bot's extractor (functions/api/extractor.ts) must accept and reject exactly what the worker's reference
extractor (worker/extractor.py) does. Every tarball the reference suite builds is fed to both; the outcomes (accepted
file map, or rejection) must agree. Messages may differ in wording; the error *class* and the file maps may not."""
import base64, gzip, io, json, shutil, subprocess, sys, tarfile
from pathlib import Path
import pytest
from worker.extractor import extract_strict, PayloadError, MAX_LEAN_FILES, MAX_MEMBERS, MAX_UNPACKED, FORBIDDEN_NAMES
from tests.worker.test_extractor import tgz, LEAN, _raw_tgz, _header, _with_format, _gnu_longname_header

ROOT = Path(__file__).resolve().parents[2]
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(not NODE, reason="node not installed")

def ts_extract(data: bytes, slug: str):
    p = subprocess.run([NODE, str(ROOT / "tests" / "functions" / "extract_cli.ts"), slug], input=data, capture_output=True, cwd=ROOT)
    assert p.returncode in (0,), p.stderr.decode(errors="replace")[-2000:]
    out = json.loads(p.stdout)
    assert "crash" not in out, out.get("crash")
    return out

def py_extract(data: bytes, slug: str):
    try:
        return {"ok": True, "files": {k: base64.b64encode(v).decode() for k, v in extract_strict(data, slug).items()}}
    except PayloadError as e:
        return {"ok": False, "error": str(e)}

def same(data: bytes, slug: str = "p1"):
    py, ts = py_extract(data, slug), ts_extract(data, slug)
    assert py["ok"] == ts["ok"], f"python: {py.get('error', 'accepted')} / typescript: {ts.get('error', 'accepted')}"
    if py["ok"]:
        assert py["files"] == ts["files"]
    return py

CASES = {
    "relative_and_prefixed": tgz([("lean/Foo.lean", LEAN), ("problems/p1/writeup.tex", b"x"), ("problems/p1/lean/", None, "dir")]),
    "absolute": tgz([("/etc/passwd", b"x")]),
    "dotdot": tgz([("lean/../../x.lean", LEAN)]),
    "symlink": tgz([("lean/Foo.lean", None, "sym", "/deps/x")]),
    "hardlink": tgz([("lean/Foo.lean", LEAN), ("lean/Bar.lean", None, "hard", "lean/Foo.lean")]),
    "chardev": tgz([("lean/dev", None, "chr", "")]),
    "other_problem": tgz([("problems/other/lean/Foo.lean", LEAN)]),
    "hidden": tgz([("lean/.lake/x", b"x")]),
    "lakefile": tgz([("lakefile.toml", b"x"), ("lean/Foo.lean", LEAN)]),
    "toolchain": tgz([("lean/lean-toolchain", b"x")]),
    "non_utf8_lean": tgz([("lean/Foo.lean", b"\xff\xfe bad")]),
    "too_many_members": tgz([(f"notes/{i}.txt", b"x") for i in range(401)]),
    "too_big": tgz([("a.txt", b"\0" * (4 * 1024 * 1024 + 1)), ("b.txt", b"\0" * (4 * 1024 * 1024))]),
    "too_many_lean": tgz([(f"lean/F{i}.lean", LEAN) for i in range(MAX_LEAN_FILES + 1)]),
    "max_lean": tgz([(f"lean/F{i}.lean", LEAN) for i in range(MAX_LEAN_FILES)]),
    "not_a_tar": b"not a tar",
    "empty_dot_components": tgz([("./lean//Foo.lean", LEAN), ("problems/./p1/./writeup.tex", b"w"), ("./", None, "dir")]),
    "size_bomb_header": _raw_tgz(_header("data/big.bin", 1 << 30) + b"x" * 512 + b"\0" * 1024),
    "truncated_member": _raw_tgz(_header("data/x.bin", 4096) + b"x" * 512),
    "gzip_bomb": gzip.compress(b"\0" * (64 * 1024 * 1024), compresslevel=9, mtime=0),
    "pax_bomb": _raw_tgz(_header("././@PaxHeader", 32 * 1024 * 1024, type_=tarfile.XHDTYPE) + b"\0" * (32 * 1024 * 1024) + _header("lean/Foo.lean", 0) + b"\0" * 1024),
    "pax_long_escape": _with_format([("lean/" + "a" * 150 + "/../../../x.lean", LEAN)], tarfile.PAX_FORMAT),
    "gnu_long_escape": _with_format([("lean/" + "a" * 150 + "/../../../x.lean", LEAN)], tarfile.GNU_FORMAT),
    "pax_long_ok": _with_format([("lean/" + "b" * 150 + "/Foo.lean", LEAN)], tarfile.PAX_FORMAT),
    "gnu_long_ok": _with_format([("lean/" + "b" * 150 + "/Foo.lean", LEAN)], tarfile.GNU_FORMAT),
    "pax_path_override_other": _with_format([("lean/X.lean", LEAN)], tarfile.PAX_FORMAT, pax={"path": "problems/other/lean/X.lean"}),
    "pax_path_override_abs": _with_format([("lean/X.lean", LEAN)], tarfile.PAX_FORMAT, pax={"path": "/etc/shadow"}),
    "duplicate_plain": tgz([("lean/Foo.lean", LEAN), ("lean/Foo.lean", b"theorem other : True := trivial\n")]),
    "duplicate_prefixed": tgz([("lean/Foo.lean", LEAN), ("problems/p1/lean/Foo.lean", LEAN)]),
    "duplicate_dotted": tgz([("lean/Foo.lean", LEAN), ("./lean//Foo.lean", LEAN)]),
    "conflict_file_then_dir": tgz([("lean/Foo", b"x"), ("lean/Foo/Bar.lean", LEAN)]),
    "conflict_dir_then_file": tgz([("lean/Foo/Bar.lean", LEAN), ("lean/Foo", b"x")]),
    "directories_only": tgz([("lean", None, "dir"), ("problems/p1", None, "dir"), ("problems", None, "dir"), ("notes/a", None, "dir")]),
    "other_prefix_p10": tgz([("problems/p10/lean/X.lean", LEAN)]),
    "other_prefix_bare": tgz([("problems/X.lean", LEAN)]),
    "problems_as_file": tgz([("problems", LEAN)]),
    "forbidden_dir": tgz([("lean/lean-toolchain", None, "dir")]),
    "binary_outside_lean": tgz([("compute/data.csv", bytes(range(256)))]),
    "binary_under_lean": tgz([("lean/data.csv", bytes(range(256)))]),
    "fifo": _raw_tgz(_header("lean/x", 0, type_=tarfile.FIFOTYPE, fmt=tarfile.GNU_FORMAT) + b"\0" * 1024),
    "blockdev": _raw_tgz(_header("lean/x", 0, type_=tarfile.BLKTYPE, fmt=tarfile.GNU_FORMAT) + b"\0" * 1024),
    "sparse": _raw_tgz(_header("lean/x", 0, type_=tarfile.GNUTYPE_SPARSE, fmt=tarfile.GNU_FORMAT) + b"\0" * 1024),
    "members_cap_exact": tgz([(f"notes/{i}.txt", b"x") for i in range(MAX_MEMBERS)]),
    "members_cap_dirs": tgz([(f"notes/{i}.txt", b"x") for i in range(MAX_MEMBERS - 1)] + [("d1", None, "dir"), ("d2", None, "dir")]),
    "unpacked_cap_exact": tgz([("a.bin", b"\0" * (MAX_UNPACKED // 2)), ("b.bin", b"\0" * (MAX_UNPACKED // 2))]),
    "empty_bytes": b"",
    "empty_gzip": gzip.compress(b"", mtime=0),
    "gzip_text": gzip.compress(b"hello world" * 100, mtime=0),
    "truncated_tgz": tgz([])[:20],
    "trailing_garbage": tgz([("a.txt", b"x")]) + b"trailing garbage",
    "newline_in_name": tgz([("lean/Foo.lean\n", LEAN)]),
    "newline_segment": tgz([("lean\n/Foo.lean", b"\xff")]),
    "forbidden_newline": tgz([("lakefile.toml\n", b"x")]),
    "deep_gnu_chain": _raw_tgz(_gnu_longname_header(b"a" * 100) * 3000 + _header("x.txt", 0, fmt=tarfile.GNU_FORMAT) + b"\0" * 1024),
    "long_invalid_name": tgz([("/" + "a" * 5000, b"x")]),
    "long_pax_override": _with_format([("lean/X.lean", LEAN)], tarfile.PAX_FORMAT, pax={"path": "problems/other/" + "b" * 5000}),
}
for where in ("", "lean/", "lean/Sub/", "notes/", "problems/p1/", "problems/p1/lean/"):
    for forbidden in sorted(FORBIDDEN_NAMES):
        CASES[f"forbidden_{where.replace('/', '_')}{forbidden}"] = tgz([(where + forbidden, b"x")])
for name in ("a/../../x", "./..", "lean/./../x.lean", "lean/sub/../../../x.lean", "..", "../x", "/lean/Foo.lean", "//lean/Foo.lean",
             "lean\\..\\..\\x.lean", "C:/x.lean", "lean/C:\\x.lean", "lean/a b.lean", "lean/\x01.lean"):
    CASES[f"name_{name!r}"] = tgz([(name, LEAN)])

@pytest.mark.parametrize("case", sorted(CASES))
def test_same_outcome(case):
    same(CASES[case])

@pytest.mark.parametrize("slug", ["", "..", "a/b", ".hidden", "p 1", "p1\n"])
def test_bad_slug_same_outcome(slug):
    out = same(tgz([("lean/Foo.lean", LEAN)]), slug)
    assert not out["ok"]

def test_client_pack_shape_roundtrips_in_both():
    buf = io.BytesIO()
    gz = gzip.GzipFile(fileobj=buf, mode="wb", mtime=0)
    with tarfile.open(fileobj=gz, mode="w|") as t:
        for name, data in [("lean/A.lean", LEAN), ("lean/Sub/B.lean", LEAN), ("writeup.tex", b"\\begin{document}"), ("compute/report.md", b"# r"), ("verification-1.md", b"ok")]:
            ti = tarfile.TarInfo(name); ti.size, ti.mode, ti.uid, ti.gid, ti.uname, ti.gname, ti.mtime = len(data), 0o644, 0, 0, "", "", 0
            t.addfile(ti, io.BytesIO(data))
    gz.close()
    out = same(buf.getvalue())
    assert set(out["files"]) == {"lean/A.lean", "lean/Sub/B.lean", "writeup.tex", "compute/report.md", "verification-1.md"}

def test_long_error_messages_are_bounded_in_both():
    for data in (tgz([("/" + "a" * 5000, b"x")]), _with_format([("lean/X.lean", LEAN)], tarfile.PAX_FORMAT, pax={"path": "problems/other/" + "b" * 5000})):
        assert len(py_extract(data, "p1")["error"]) < 400 and len(ts_extract(data, "p1")["error"]) < 400
