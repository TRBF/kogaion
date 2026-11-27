# Usage: set NAMES (list of ctbllib names) and OUTFILE before reading this file.
# For each simple G and each maximal subgroup H (ctbllib Maxes), compute
#   pi = 1_H^G, D = {classes with pi=0}, N(g) = #{(x,y) in Delta^2 : xy = g}
#   N(g) = (1/|G|) sum_chi S_chi^2 conj(chi(g)) / chi(1),  S_chi = sum_{C in D} |C| chi(C).
# Exact cyclotomic arithmetic. Also tests whether G = {1} u CD for single classes C,D in D.

PairCheck := function(t, irr, D, ncl)
  # returns a pair [i,j] (i<=j, classes in D) with every non-identity class in C_i C_j, or fail.
  local i, j, w, k, ok, chi, s, deg, cands;
  deg := List(irr, x -> x[1]);
  for i in D do
    for j in D do
      if j < i then continue; fi;
      w := List([1..Length(irr)], c -> irr[c][i]*irr[c][j]/deg[c]);
      ok := true;
      for k in [2..ncl] do
        s := Sum([1..Length(irr)], c -> w[c]*GaloisCyc(irr[c][k], -1));
        if s = 0 then ok := false; break; fi;
      od;
      if ok then return [i,j]; fi;
    od;
  od;
  return fail;
end;

AnalyseTable := function(name, out)
  local t, mx, sizes, irr, ncl, cn, ord, k, s, fus, pi, D, Dsz, S, N, ratio, minr, mink, bad, delta, h, i, pc, exp, line, orders, kk;
  t := CharacterTable(name);
  if not HasMaxes(t) then
    AppendTo(out, "GROUP ", name, " NOMAXES\n"); return;
  fi;
  mx := Maxes(t);
  sizes := SizesConjugacyClasses(t);
  irr := List(Irr(t), ValuesOfClassFunction);
  ncl := NrConjugacyClasses(t);
  cn := ClassNames(t, "ATLAS");
  ord := Size(t);
  AppendTo(out, "GROUP ", name, " order=", ord, " ncl=", ncl, " nmaxes=", Length(mx), "\n");
  for h in mx do
    s := CharacterTable(h);
    if s = fail then AppendTo(out, "  MAX ", h, " NOTABLE\n"); continue; fi;
    fus := GetFusionMap(s, t);
    if fus = fail then AppendTo(out, "  MAX ", h, " NOFUSION\n"); continue; fi;
    pi := ValuesOfClassFunction(Induced(s, t, [TrivialCharacter(s)])[1]);
    D := Filtered([1..ncl], i -> pi[i] = 0);
    Dsz := Sum(sizes{D});
    delta := Dsz/ord;
    S := List(irr, chi -> Sum(D, i -> sizes[i]*chi[i]));
    N := [];
    for k in [1..ncl] do
      N[k] := Sum([1..Length(irr)], c -> S[c]^2 * GaloisCyc(irr[c][k], -1) / irr[c][1]) / ord;
      if not IsRat(N[k]) or not IsInt(N[k]) or N[k] < 0 then
        Error("non-integer count ", name, " ", h, " ", k, " ", N[k]);
      fi;
    od;
    exp := Dsz^2/ord;
    bad := Filtered([1..ncl], k -> N[k] = 0);
    ratio := List([2..ncl], k -> N[k]/exp);
    minr := Minimum(ratio);
    mink := Position(ratio, minr) + 1;
    if Length(bad) = 0 then
      if ncl <= 400 then pc := PairCheck(t, irr, D, ncl); else pc := "skipped"; fi;
      if IsList(pc) and not IsString(pc) then pc := Concatenation(cn[pc[1]], "*", cn[pc[2]]); fi;
    else
      pc := "n/a";
    fi;
    line := Concatenation("  MAX ", h, " index=", String(ord/Size(s)),
      " delta=", String(delta), " (~", String(Float(delta)), ")",
      " Dclasses=", String(cn{D}),
      " BAD=", String(cn{bad}),
      " VERDICT=", ShallowCopy(String(Length(bad)=0)),
      " hardest=", cn[mink], " ratio=", String(Float(minr)),
      " pair1CD=", String(pc), "\n");
    AppendTo(out, line);
  od;
end;

OUTSTREAM := OutputTextFile(OUTFILE, true);;
SetPrintFormattingStatus(OUTSTREAM, false);
for nm in NAMES do
  AnalyseTable(nm, OUTSTREAM);
od;
AppendTo(OUTSTREAM, "DONE\n");
CloseStream(OUTSTREAM);
QUIT;
