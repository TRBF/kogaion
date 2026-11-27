"""Check that every lag fact (y before x) in a core log is implied by cross-lag (R, K=1):
opposite sign classes and |x| > R|y| + 1; and that each listed AP is a genuine 4-AP."""
import sys, ast
from fractions import Fraction
for fn,R in [('core_3_2_K1.log','3/2'),('core_5_3_K1.log','5/3'),('core_7_4_K1.log','7/4')]:
    R=Fraction(R); t=open(fn).read()
    aps=ast.literal_eval(t.split('APs:')[1].split('\n')[0].strip())
    lags=ast.literal_eval(t.split('lag facts (y before x):')[1].split('\n')[0].strip())
    ok=all(((x>=0)!=(y>=0)) and abs(x)>R*abs(y)+1 for y,x in lags)
    ok2=all(a[1]-a[0]==a[2]-a[1]==a[3]-a[2]!=0 for a in aps)
    print(fn,'lag facts valid:',ok,' APs valid:',ok2, len(aps), len(lags))
