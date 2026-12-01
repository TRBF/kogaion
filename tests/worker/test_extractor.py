import gzip, io, tarfile, time
import pytest
from worker.extractor import extract_strict, PayloadError, MAX_LEAN_FILES

def tgz(entries):
    """entries: (name, data) for a regular file, or (name, None, kind, target) for dir/sym/hard/chr."""
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as t:
        for e in entries:
            name, data = e[0], e[1]
            ti = tarfile.TarInfo(name)
            if data is None:
                kind, target = e[2], e[3] if len(e) > 3 else ""
                ti.type = {"dir": tarfile.DIRTYPE, "sym": tarfile.SYMTYPE, "hard": tarfile.LNKTYPE, "chr": tarfile.CHRTYPE}[kind]
                ti.linkname = target
                t.addfile(ti)
            else:
                ti.size = len(data); t.addfile(ti, io.BytesIO(data))
    return buf.getvalue()

LEAN = b"theorem Fixture.t : True := trivial\n"

def test_relative_and_prefixed_paths_normalise_to_problem_relative():
    files = extract_strict(tgz([("lean/Foo.lean", LEAN), ("problems/p1/writeup.tex", b"x"), ("problems/p1/lean/", None, "dir")]), "p1")
    assert files == {"lean/Foo.lean": LEAN, "writeup.tex": b"x"}

@pytest.mark.parametrize("entries,msg", [
    ([("/etc/passwd", b"x")], "absolute"),
    ([("lean/../../x.lean", LEAN)], ".."),
    ([("lean/Foo.lean", None, "sym", "/deps/x")], "symlink"),
    ([("lean/Foo.lean", LEAN), ("lean/Bar.lean", None, "hard", "lean/Foo.lean")], "hardlink"),
    ([("lean/dev", None, "chr", "")], "device"),
    ([("problems/other/lean/Foo.lean", LEAN)], "outside problems/p1/"),
    ([("lean/.lake/x", b"x")], "hidden"),
    ([("lakefile.toml", b"x"), ("lean/Foo.lean", LEAN)], "lakefile.toml"),
    ([("lean/lean-toolchain", b"x")], "lean-toolchain"),
    ([("lean/Foo.lean", b"\xff\xfe bad")], "UTF-8"),
])
def test_rejections(entries, msg):
    with pytest.raises(PayloadError) as e:
        extract_strict(tgz(entries), "p1")
    assert msg in str(e.value)

def test_member_count_size_and_lean_file_caps():
    with pytest.raises(PayloadError, match="members"):
        extract_strict(tgz([(f"notes/{i}.txt", b"x") for i in range(401)]), "p1")
    with pytest.raises(PayloadError, match="unpacked"):
        extract_strict(tgz([("a.txt", b"\0" * (4 * 1024 * 1024 + 1)), ("b.txt", b"\0" * (4 * 1024 * 1024))]), "p1")
    with pytest.raises(PayloadError, match="lean files"):
        extract_strict(tgz([(f"lean/F{i}.lean", LEAN) for i in range(MAX_LEAN_FILES + 1)]), "p1")
    assert len(extract_strict(tgz([(f"lean/F{i}.lean", LEAN) for i in range(MAX_LEAN_FILES)]), "p1")) == MAX_LEAN_FILES

def test_not_a_tarball():
    with pytest.raises(PayloadError, match="gzip tar"):
        extract_strict(b"not a tar", "p1")

# ---- additional security cases (beyond the brief) ----

from worker.extractor import MAX_UNPACKED, MAX_MEMBERS, FORBIDDEN_NAMES

def _raw_tgz(raw: bytes) -> bytes:
    return gzip.compress(raw, mtime=0)

def _header(name, size, type_=tarfile.REGTYPE, fmt=tarfile.USTAR_FORMAT) -> bytes:
    ti = tarfile.TarInfo(name); ti.size = size; ti.type = type_
    return ti.tobuf(format=fmt)

def _with_format(entries, fmt, pax=None):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz", format=fmt) as t:
        for name, data in entries:
            ti = tarfile.TarInfo(name); ti.size = len(data)
            if pax: ti.pax_headers = dict(pax)
            t.addfile(ti, io.BytesIO(data))
    return buf.getvalue()

@pytest.mark.parametrize("name", [
    "a/../../x", "./..", "lean/./../x.lean", "lean/sub/../../../x.lean", "..", "../x",
    "/lean/Foo.lean", "//lean/Foo.lean",
])
def test_escaping_names_rejected(name):
    with pytest.raises(PayloadError):
        extract_strict(tgz([(name, b"x")]), "p1")

@pytest.mark.parametrize("name", ["lean\\..\\..\\x.lean", "C:/x.lean", "lean/C:\\x.lean", "lean/a b.lean", "lean/\x01.lean"])
def test_backslash_drive_and_odd_characters_are_plain_characters_and_rejected(name):
    # '\' and ':' are not separators on POSIX; they are just characters, and the segment whitelist rejects them
    with pytest.raises(PayloadError):
        extract_strict(tgz([(name, LEAN)]), "p1")

def test_empty_and_dot_components_are_normalised_away():
    files = extract_strict(tgz([("./lean//Foo.lean", LEAN), ("problems/./p1/./writeup.tex", b"w"), ("./", None, "dir")]), "p1")
    assert files == {"lean/Foo.lean": LEAN, "writeup.tex": b"w"}

def test_size_bomb_declared_size_rejected_without_reading():
    # header declares 1 GiB but carries only a few bytes: must hit the unpacked cap, not allocate
    raw = _header("data/big.bin", 1 << 30) + b"x" * 512 + b"\0" * 1024
    t0 = time.monotonic()
    with pytest.raises(PayloadError, match="unpacked"):
        extract_strict(_raw_tgz(raw), "p1")
    assert time.monotonic() - t0 < 5

def test_truncated_member_rejected():
    raw = _header("data/x.bin", 4096) + b"x" * 512
    with pytest.raises(PayloadError):
        extract_strict(_raw_tgz(raw), "p1")

def test_gzip_bomb_stops_at_cap():
    # 64 MiB of zeros (a valid but empty tar if fully read) compresses to ~64 KiB
    bomb = gzip.compress(b"\0" * (64 * 1024 * 1024), compresslevel=9, mtime=0)
    assert len(bomb) < 200 * 1024
    with pytest.raises(PayloadError, match="unpacked"):
        extract_strict(bomb, "p1")

def test_pax_header_bomb_stops_at_cap():
    # a pax extended header that declares a 32 MiB record (tarfile would read it whole into memory)
    size = 32 * 1024 * 1024
    raw = _header("././@PaxHeader", size, type_=tarfile.XHDTYPE) + b"\0" * size + _header("lean/Foo.lean", 0) + b"\0" * 1024
    with pytest.raises(PayloadError, match="unpacked"):
        extract_strict(_raw_tgz(raw), "p1")

@pytest.mark.parametrize("fmt", [tarfile.PAX_FORMAT, tarfile.GNU_FORMAT])
def test_long_name_headers_do_not_bypass_path_checks(fmt):
    long_escape = "lean/" + "a" * 150 + "/../../../x.lean"
    with pytest.raises(PayloadError, match=r"\.\."):
        extract_strict(_with_format([(long_escape, LEAN)], fmt), "p1")
    long_ok = "lean/" + "b" * 150 + "/Foo.lean"
    assert extract_strict(_with_format([(long_ok, LEAN)], fmt), "p1") == {long_ok: LEAN}

def test_pax_path_override_is_what_gets_checked():
    data = _with_format([("lean/X.lean", LEAN)], tarfile.PAX_FORMAT, pax={"path": "problems/other/lean/X.lean"})
    with pytest.raises(PayloadError, match="outside problems/p1/"):
        extract_strict(data, "p1")
    data = _with_format([("lean/X.lean", LEAN)], tarfile.PAX_FORMAT, pax={"path": "/etc/shadow"})
    with pytest.raises(PayloadError, match="absolute"):
        extract_strict(data, "p1")

@pytest.mark.parametrize("entries", [
    [("lean/Foo.lean", LEAN), ("lean/Foo.lean", b"theorem other : True := trivial\n")],
    [("lean/Foo.lean", LEAN), ("problems/p1/lean/Foo.lean", LEAN)],
    [("lean/Foo.lean", LEAN), ("./lean//Foo.lean", LEAN)],
])
def test_duplicate_members_rejected(entries):
    with pytest.raises(PayloadError, match="duplicate"):
        extract_strict(tgz(entries), "p1")

@pytest.mark.parametrize("entries", [
    [("lean/Foo", b"x"), ("lean/Foo/Bar.lean", LEAN)],
    [("lean/Foo/Bar.lean", LEAN), ("lean/Foo", b"x")],
])
def test_file_directory_conflict_rejected(entries):
    with pytest.raises(PayloadError, match="conflict"):
        extract_strict(tgz(entries), "p1")

def test_directories_contribute_nothing():
    assert extract_strict(tgz([("lean", None, "dir"), ("problems/p1", None, "dir"), ("problems", None, "dir"), ("notes/a", None, "dir")]), "p1") == {}

@pytest.mark.parametrize("name", ["problems/p10/lean/X.lean", "problems/p/lean/X.lean", "problems/other-slug/lean/X.lean", "problems/X.lean", "problems"])
def test_other_problem_prefix_rejected(name):
    with pytest.raises(PayloadError, match="outside problems/p1/"):
        extract_strict(tgz([(name, LEAN)]), "p1")

@pytest.mark.parametrize("where", ["", "lean/", "lean/Sub/", "notes/", "problems/p1/", "problems/p1/lean/"])
@pytest.mark.parametrize("forbidden", sorted(FORBIDDEN_NAMES))
def test_forbidden_names_anywhere(where, forbidden):
    with pytest.raises(PayloadError, match=forbidden):
        extract_strict(tgz([(where + forbidden, b"x")]), "p1")

def test_forbidden_name_as_directory_rejected():
    with pytest.raises(PayloadError, match="lean-toolchain"):
        extract_strict(tgz([("lean/lean-toolchain", None, "dir")]), "p1")

def test_binary_outside_lean_is_fine_but_not_under_lean():
    blob = bytes(range(256))
    assert extract_strict(tgz([("compute/data.csv", blob)]), "p1") == {"compute/data.csv": blob}
    with pytest.raises(PayloadError, match="UTF-8"):
        extract_strict(tgz([("lean/data.csv", blob)]), "p1")

def test_fifo_block_device_and_sparse_rejected():
    for type_, word in [(tarfile.FIFOTYPE, "fifo"), (tarfile.BLKTYPE, "device"), (tarfile.GNUTYPE_SPARSE, "sparse")]:
        raw = _header("lean/x", 0, type_=type_, fmt=tarfile.GNU_FORMAT) + b"\0" * 1024
        with pytest.raises(PayloadError, match=word):
            extract_strict(_raw_tgz(raw), "p1")

@pytest.mark.parametrize("slug", ["", "..", "a/b", ".hidden", "p 1"])
def test_bad_slug_rejected(slug):
    with pytest.raises(PayloadError, match="slug"):
        extract_strict(tgz([("lean/Foo.lean", LEAN)]), slug)

def test_members_cap_counts_directories_and_exact_cap_passes():
    ok = [(f"notes/{i}.txt", b"x") for i in range(MAX_MEMBERS)]
    assert len(extract_strict(tgz(ok), "p1")) == MAX_MEMBERS
    with pytest.raises(PayloadError, match="members"):
        extract_strict(tgz(ok[:-1] + [("d1", None, "dir"), ("d2", None, "dir")]), "p1")

def test_exact_unpacked_cap_passes():
    half = MAX_UNPACKED // 2
    assert len(extract_strict(tgz([("a.bin", b"\0" * half), ("b.bin", b"\0" * half)]), "p1")) == 2

@pytest.mark.parametrize("data", [b"", gzip.compress(b"", mtime=0), gzip.compress(b"hello world" * 100, mtime=0), tgz([])[:20], tgz([("a.txt", b"x")]) + b"trailing garbage"])
def test_garbage_inputs_raise_payload_error(data):
    with pytest.raises(PayloadError):
        extract_strict(data, "p1")

def test_client_pack_shape_roundtrips():
    # mirrors scripts/kogaion_sync.py _pack: streamed gzip tar, mode 0644, uid/gid 0, problem-relative names
    buf = io.BytesIO()
    gz = gzip.GzipFile(fileobj=buf, mode="wb", mtime=0)
    with tarfile.open(fileobj=gz, mode="w|") as t:
        for name, data in [("lean/A.lean", LEAN), ("lean/Sub/B.lean", LEAN), ("writeup.tex", b"\\begin{document}"), ("compute/report.md", b"# r"), ("verification-1.md", b"ok")]:
            ti = tarfile.TarInfo(name); ti.size, ti.mode, ti.uid, ti.gid, ti.uname, ti.gname, ti.mtime = len(data), 0o644, 0, 0, "", "", 0
            t.addfile(ti, io.BytesIO(data))
    gz.close()
    assert set(extract_strict(buf.getvalue(), "p1")) == {"lean/A.lean", "lean/Sub/B.lean", "writeup.tex", "compute/report.md", "verification-1.md"}

# ---- fix round (post task-3 review) ----

def test_trailing_newline_in_member_name_rejected():
    # SEGMENT was applied with re.match(r"^...$"), and $ matches just before a trailing '\n';
    # a member name ending in '\n' must still be rejected.
    with pytest.raises(PayloadError):
        extract_strict(tgz([("lean/Foo.lean\n", LEAN)]), "p1")

def test_trailing_newline_in_slug_rejected():
    with pytest.raises(PayloadError, match="slug"):
        extract_strict(tgz([("lean/Foo.lean", LEAN)]), "p1\n")

def test_embedded_newline_segment_with_non_utf8_payload_rejected():
    # "lean\n/Foo.lean" used to pass the SEGMENT check (the '\n' hid behind '$') and then
    # rel.startswith("lean/") was False, so the UTF-8 check under lean/ was skipped too.
    with pytest.raises(PayloadError):
        extract_strict(tgz([("lean\n/Foo.lean", b"\xff")]), "p1")

def test_forbidden_name_with_trailing_newline_rejected():
    # "lakefile.toml\n" used to slip past the FORBIDDEN_NAMES check via the same '$'/'\n' gap.
    with pytest.raises(PayloadError):
        extract_strict(tgz([("lakefile.toml\n", b"x")]), "p1")

def _gnu_longname_header(payload: bytes) -> bytes:
    ti = tarfile.TarInfo("ignored")
    ti.type = tarfile.GNUTYPE_LONGNAME
    ti.size = len(payload)
    buf = ti.tobuf(format=tarfile.GNU_FORMAT)
    rem = len(payload) % tarfile.BLOCKSIZE
    pad = b"\0" * (tarfile.BLOCKSIZE - rem if rem else 0)
    return buf + payload + pad

def test_deep_gnu_longname_chain_rejected_not_recursion_error():
    # ~3000 consecutive GNU long-name headers (~3 MiB raw, well under the 12 MiB cap) make
    # CPython's tarfile recurse once per header while resolving the real entry; a long enough
    # chain blows the interpreter's recursion limit. Must surface as PayloadError, not RecursionError.
    header = _gnu_longname_header(b"a" * 100)
    chain = header * 3000
    final = tarfile.TarInfo("x.txt"); final.size = 0
    raw = chain + final.tobuf(format=tarfile.GNU_FORMAT) + b"\0" * 1024
    with pytest.raises(PayloadError, match="tar header chain too deep"):
        extract_strict(_raw_tgz(raw), "p1")

def test_long_name_error_message_is_bounded():
    # a very long (but otherwise invalid) member name must not be echoed whole into the message.
    name = "/" + "a" * 5000
    with pytest.raises(PayloadError) as e:
        extract_strict(tgz([(name, b"x")]), "p1")
    assert len(str(e.value)) < 400

def test_long_pax_override_error_message_is_bounded():
    data = _with_format([("lean/X.lean", LEAN)], tarfile.PAX_FORMAT, pax={"path": "problems/other/" + "b" * 5000})
    with pytest.raises(PayloadError) as e:
        extract_strict(data, "p1")
    assert len(str(e.value)) < 400
