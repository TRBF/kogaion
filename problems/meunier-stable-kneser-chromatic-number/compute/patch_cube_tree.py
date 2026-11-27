p='/data/code/conjecturesgobrr/problems/meunier-stable-kneser-chromatic-number/compute/cube.py'
src=open(p).read()
src=src.replace("""leaves = list(itertools.product(range(c), repeat=d))""","""# decision tree over split vertices; children of a node = all c colours of the next split vertex
# (complete because of the at-least-one-colour clause). A node whose units already give a
# unit-propagation conflict is closed there (recorded as 'UP'); others are expanded to depth d.
_S = Cadical195(bootstrap_with=cls)
leaves, up_closed = [], []
def expand(prefix):
    units = [var(v, j) for v, j in zip(split, prefix)]
    ok, _ = _S.propagate(assumptions=units)
    if not ok: up_closed.append(prefix); return
    if len(prefix) == d: leaves.append(prefix); return
    for j in range(c): expand(prefix + (j,))
expand(())
_S.delete()""")
src=src.replace("""leaves={len(leaves)}", flush=True)""","""leaves={len(leaves)} UP-closed nodes={len(up_closed)}", flush=True)
    json.dump({"split": split, "up_closed": up_closed, "leaves": leaves}, open(os.path.join(wd, "tree.json"), "w"))""")
open(p,'w').write(src)
