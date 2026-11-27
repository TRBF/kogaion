"""Sanity checks for elementary lemmas (attempt 02-forcing).
1. 3-AP lemma: a=first entry, b=first later entry > a, then 2b-a occurs after b.
2. 2-adic order on Z has no monotone 3-AP (checked on windows [-m,m]).
3. Record lemma F1: if u is an upper record and -s, -(2s+u) occur before u with
   -(2s+u) first, then (-(2s+u), -s, u, 2u+s) is a monotone 4-AP.
"""
import random, functools

def two_adic_key(x, bits=40):
    # 2-adic order: compare bits from LSB; two's complement for negatives
    y = x & ((1 << bits) - 1)
    return int(format(y, '0%db' % bits)[::-1], 2)

def has_mono_3ap(seq):
    pos = {v: i for i, v in enumerate(seq)}
    for i, a in enumerate(seq):
        for j in range(i + 1, len(seq)):
            b = seq[j]; c = 2 * b - a
            if c in pos and pos[c] > j:
                return (a, b, c)
    return None

for m in range(1, 300):
    w = sorted(range(-m, m + 1), key=two_adic_key)
    assert has_mono_3ap(w) is None, m
print("2-adic order: no monotone 3-AP on [-m,m], m<300")

# 3-AP lemma on random finite prefixes of random 'lists' (finite windows containing 2b-a)
for trial in range(20000):
    m = random.randint(2, 30)
    seq = list(range(-m, m + 1)); random.shuffle(seq)
    a = seq[0]
    bs = [x for x in seq[1:] if x > a]
    if not bs: continue
    b = bs[0]; c = 2 * b - a
    if c in seq:
        assert seq.index(c) > seq.index(b)
print("3-AP lemma ok on random windows")
