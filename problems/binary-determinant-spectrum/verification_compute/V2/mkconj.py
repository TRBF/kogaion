# Writes the known/conjectured spectra (positive values and 0) typed in by hand
# from lit_check.md (order 12) and the literature (orders 8, 9, 10).
def expand(spec):
    out = set()
    for tok in spec.split():
        if tok.startswith('['):
            a, b = tok.strip('[]').split(',')
            out.update(range(int(a), int(b) + 1))
        else:
            out.add(int(tok))
    return sorted(out)
S = {
 12: "[0,738] [740,765] [767,769] [771,774] [776,777] [779,780] [783,786] [788,789] [792,793] 795 [797,798] [800,801] 805 807 810 816 [818,819] 825 [832,833] 837 840 848 864 873 882 891 896 945 972 1024 1053 1215 1458",
 10: "[0,102] 104 105 108 110 112 116 117 120 125 128 144",
 9: "[0,40] 42 44 45 48 56",
 8: "[0,18] 20 24 32",
}
if __name__ == '__main__':
    for n, spec in S.items():
        v = expand(spec)
        open(f'conj_n{n}.txt', 'w').write(' '.join(map(str, v)) + '\n')
        print(n, len(v), 'values incl 0; max', v[-1])
