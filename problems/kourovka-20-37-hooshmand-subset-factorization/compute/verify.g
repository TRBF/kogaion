# Independent verification (GAP). expects INFILE (results JSON written by factor.py)
LoadPackage("json");
r := JsonStringToGap(StringFile(INFILE));;
toP := l -> PermList(List(l, i -> i + 1));;
G := Group(List(r.gens, toP));;
n := Size(G);;
Print("file ", INFILE, ": |G|=", n, " simple=", IsSimple(G), " type=", IsomorphismTypeInfoFiniteSimpleGroup(G).name, "\n");
if n <> r.order then Print("ORDER MISMATCH\n"); fi;
allok := true;;
for key in RecNames(r.results) do
  e := r.results.(key);
  if e.found = true then
    A := List(e.A, toP); B := List(e.B, toP);
    ok := Size(Set(A)) = e.a and Size(Set(B)) = e.b and e.a * e.b = n
          and ForAll(A, x -> x in G) and ForAll(B, x -> x in G);
    if ok then
      P := [];
      for x in A do Append(P, List(B, y -> x*y)); od;
      ok := Size(Set(P)) = n;
      Unbind(P);
    fi;
    Print("  a=", e.a, " b=", e.b, " verified=", ok, "\n");
    if not ok then allok := false; fi;
  else
    Print("  a=", e.a, " b=", e.b, " NOT FOUND (nothing to verify)\n");
  fi;
od;
Print("ALL FOUND FACTORIZATIONS VERIFIED: ", allok, "\n");
QUIT;
