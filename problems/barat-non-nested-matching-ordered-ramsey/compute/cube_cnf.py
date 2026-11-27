"""Build per-cube certification CNF: validated logged clauses (as in log_to_cnf.py) + cube units.
usage: python cube_cnf.py n m log.txt cube.cnf out.cnf"""
import sys, subprocess
n, m, logf, cubef, out = sys.argv[1:6]
subprocess.run([sys.executable, 'log_to_cnf.py', n, m, logf, out + '.tmp'], check=True)
units = [l.strip() for l in open(cubef) if l.strip()]
lines = open(out + '.tmp').read().split('\n', 1)
hdr = lines[0].split(); hdr[3] = str(int(hdr[3]) + len(units))
with open(out, 'w') as f:
    f.write(' '.join(hdr) + '\n' + '\n'.join(units) + '\n' + lines[1])
import os; os.remove(out + '.tmp')
print('cube units', units)
