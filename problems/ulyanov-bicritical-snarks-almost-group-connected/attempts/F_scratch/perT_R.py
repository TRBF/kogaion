"""For each bad nonempty T: does a 'shift set' R exist, i.e. R ⊆ V with |K∩R| = |K∩T|/2 (mod 2)
for every block K of every maximal (coarsest) partition induced by H with odd(H)=T?
If yes, Z -> Z△R is a bijection between Z4- and Z2^2-uncovered Z for this T (Lemma S).
Also prints uncov2/uncov4 for T where no R exists.
Usage: python perT_R.py N [first_graph] [last_graph]
"""
import sys, json
import networkx as nx
sys.path.insert(0, '/Users/charlesdelort/kogaion/problems/ulyanov-bicritical-snarks-almost-group-connected/attempts/F_scratch')
from perT import partitions_for_T, coarser, cover, ROOT

def solvable(n, rows):
    # rows: list of (mask, rhs) ; solve over GF(2) for R in {0,1}^n
    piv = {}
    for mask, rhs in rows:
        while mask:
            h = mask.bit_length() - 1
            if h in piv:
                pm, pr = piv[h]; mask ^= pm; rhs ^= pr
            else:
                piv[h] = (mask, rhs); break
        if mask == 0 and rhs == 1:
            return False
    return True

def main():
    N = int(sys.argv[1]); a = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    b = int(sys.argv[3]) if len(sys.argv) > 3 else 10**9
    gi = -1
    for line in open(ROOT + 'snarks_%d.jsonl' % N):
        r = json.loads(line)
        if r.get('bicritical'): continue
        gi += 1
        if gi < a or gi > b: continue
        G = nx.from_graph6_bytes(r['g6'].encode())
        n = G.number_of_nodes(); E = list(G.edges())
        nR = 0; noR = []
        for Tl in r['Bad']:
            if not Tl: continue
            T = sum(1 << v for v in Tl)
            parts = list(partitions_for_T(G, E, set(Tl)))
            maxi = [p for p in parts if not any(q != p and coarser(q, p) for q in parts)]
            rows = [(K, (bin(K & T).count('1') // 2) & 1) for p in maxi for K in p]
            if solvable(n, rows):
                nR += 1
            else:
                u2, u4, _ = cover(n, T, parts)
                noR.append((Tl, len(maxi), u2, u4))
        z22 = r.get('Z22', {}).get('n_nonadmissible'); z4 = r.get('Z4', {}).get('n_nonadmissible')
        print('graph', gi, 'reported', z22, z4, 'badT', len(r['Bad']) - 1, 'withR', nR, 'noR', len(noR), flush=True)
        for x in noR:
            print('   noR T', x[0], 'maxparts', x[1], 'uncov2', x[2], 'uncov4', x[3], flush=True)

if __name__ == '__main__':
    main()
