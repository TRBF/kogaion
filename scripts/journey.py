#!/usr/bin/env python3
"""Journey: one problem's research history as a terminal timeline.

Read-only. Builds a list of typed events from the raw ledger lines and a summary
of problems/<slug>/, then renders them as text. Used by `ledger.py journey`.
"""
import os, re, shutil, subprocess, sys
from dataclasses import dataclass, field

KINDS = ('scout', 'litcheck', 'novelty', 'compute', 'solve', 'verify',
         'promote', 'writeup', 'lean', 'session', 'other')

# Ordered: first match wins. Tested case-insensitively against the first 40 chars.
# A promotion line always opens with the promotion phrase, so it is tested before
# verify (its tail often names the verifier that triggered it); session before lean
# because a shutdown note names the agent it interrupted.
CLASSIFIER = [(re.compile(p, re.I), k) for p, k in [
    (r'discovered by scout|scout flagged|proof written by scout', 'scout'),
    (r'lit-?\s?check', 'litcheck'),
    (r'novelty', 'novelty'),
    (r'promoted to|upgraded to|downgraded to', 'promote'),
    (r'session|ledger bookkeeping|ledger lint|merged from', 'session'),
    (r'computer|computation|gap round|drat-instance|\bsat\b', 'compute'),
    (r'critique|verifier|verification', 'verify'),
    (r'solver|attempt|^\W*round', 'solve'),
    (r'write-?up', 'writeup'),
    (r'\blean\b|formaliz|6\.4', 'lean'),
]]


def classify(note):
    head = (note or '')[:40]
    for rx, kind in CLASSIFIER:
        if rx.search(head):
            return kind
    return 'other'


@dataclass
class Event:
    t: str                 # ISO timestamp from the ledger line
    kind: str              # one of KINDS
    status: 'str | None'   # status set by this line, or None
    text: str


@dataclass
class Artifacts:
    attempts: list = field(default_factory=list)       # attempt basenames without .md
    verifications: list = field(default_factory=list)  # (filename, verdict line)
    lean: str = 'none'                                 # yes | partial | wip | none
    lean_detail: str = ''
    writeup: str = ''                                  # '', 'tex', 'pdf 11 pp · tex'
    compute_dirs: list = field(default_factory=list)
    ladder: dict = field(default_factory=dict)         # {'6.1': 'done', ...}


@dataclass
class Journey:
    slug: str
    status: 'str | None'
    title: str
    N: 'float | None'
    T: 'float | None'
    source: str
    lean: 'str | None'
    events: list
    artifacts: 'Artifacts | None'
