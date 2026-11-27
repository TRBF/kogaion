#!/bin/bash
P=/data/code/conjecturesgobrr/.venv/bin/python3
cd "$(dirname "$0")"
$P vdriver.py cyc 6 5 5 4 2 5 3
$P vdriver.py cyc 8 7 7 7 7 7 6 4 3
$P vdriver.py cyc 10 9 9 9 9 9 9 9 7 8 2
$P vdriver.py cyc0 12 10 10 10 10 10 10 10 10 9 10 10
$P vdriver.py cyc 12 11 11 11 11 11 11 11 11 11 11 9 1
