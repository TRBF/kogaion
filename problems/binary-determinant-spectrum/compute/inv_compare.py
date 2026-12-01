"""Compare the sets of (v, a, tr G^2..tr G^8) invariants of two candidate file sets.
usage: python inv_compare.py n filesA(comma-separated) filesB(comma-separated)"""
import sys
from sample_check import load_cands
n = int(sys.argv[1])
A = load_cands(sys.argv[2].split(","), n); B = load_cands(sys.argv[3].split(","), n)
sa = {(v,) + i for v in A for i in A[v]}; sb = {(v,) + i for v in B for i in B[v]}
print("A distinct invariants:", len(sa), " B:", len(sb), " A-B:", len(sa - sb), " B-A:", len(sb - sa))
print("values A:", len(A), " values B:", len(B), " equal value sets:", set(A) == set(B))
