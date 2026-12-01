"""INTENTIONALLY MALICIOUS TEST INPUT: a tar symlink into the read-only deps mount. Built at run time so no
symlink is ever committed to git."""
import tarfile
from worker.run_fixtures import pack

def build() -> bytes:
    ln = tarfile.TarInfo("lean/Mathlib.lean")
    ln.type, ln.linkname, ln.mode = tarfile.SYMTYPE, "/deps/packages/mathlib/Mathlib.lean", 0o777
    return pack([("lean/Fixture.lean", b"import Mathlib\ntheorem Fixture.t : True := trivial\n"), ln])
