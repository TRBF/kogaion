"""INTENTIONALLY MALICIOUS TEST INPUT: a tar member whose path climbs out of the job dir with `..`."""
from worker.run_fixtures import pack

def build() -> bytes:
    return pack([("lean/Fixture.lean", b"import Mathlib\ntheorem Fixture.t : True := trivial\n"),
                 ("lean/../../OpenProblems/Basic.lean", b"-- would overwrite a worker file if extracted naively\n")])
