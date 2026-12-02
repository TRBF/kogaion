ExactCover := function(N, rows, need)
  # rows: list of sets of column indices (1..N). choose 'need' rows partitioning [1..N]. returns list of row indices or fail.
  local colrows, c, r, covered, chosen, rec_, nodes;
  colrows := List([1..N], c -> []);
  for r in [1..Length(rows)] do for c in rows[r] do Add(colrows[c], r); od; od;
  covered := BlistList([1..N], []); chosen := []; nodes := 0;
  rec_ := function()
    local best, bestn, c, cand, r, cnt;
    if Length(chosen) = need then return ForAll(covered, x -> x); fi;
    nodes := nodes + 1; if nodes > 200000 then return false; fi;
    best := 0; bestn := infinity;
    for c in [1..N] do
      if not covered[c] then
        cnt := Number(colrows[c], r -> ForAll(rows[r], d -> not covered[d]));
        if cnt < bestn then bestn := cnt; best := c; fi;
        if cnt = 0 then return false; fi;
      fi;
    od;
    for r in colrows[best] do
      if ForAll(rows[r], d -> not covered[d]) then
        for c in rows[r] do covered[c] := true; od; Add(chosen, r);
        if rec_() then return true; fi;
        Remove(chosen); for c in rows[r] do covered[c] := false; od;
      fi;
    od;
    return false;
  end;
  if rec_() then return ShallowCopy(chosen); fi;
  return fail;
end;

TryFactor := function(G, elts, a, b, H, K, tries)
  # returns [A,B] or fail
  local n, h, k, dcs, idx, i, e, N, RT, LT, xs, X, rows, Yc, t, row, sol, A, B, P;
  n := Size(G); h := Size(H); k := Size(K);
  dcs := DoubleCosets(G, H, K); N := Length(dcs);
  if N * h * k <> n then Error("not coprime?"); fi;
  idx := [];
  for i in [1..N] do for e in AsList(dcs[i]) do idx[PositionSorted(elts, e)] := i; od; od;
  RT := List(RightTransversal(G, H));            # reps of right cosets Hx
  LT := List(RightTransversal(G, K), t -> t^-1); # reps of left cosets yK
  for t in [1..tries] do
    X := [One(G)];
    while Length(X) < a/h do
      xs := Random(RT);
      if ForAll(X, x -> not (xs*x^-1 in H)) then Add(X, xs); fi;
    od;
    rows := []; Yc := [];
    for e in LT do
      row := Set(List(X, x -> idx[PositionSorted(elts, x*e)]));
      if Length(row) = Length(X) then Add(rows, row); Add(Yc, e); fi;
    od;
    sol := ExactCover(N, rows, b/k);
    if sol <> fail then
      A := Concatenation(List(X, x -> List(AsList(H), y -> y*x)));     # A = H X
      B := Concatenation(List(sol, r -> List(AsList(K), z -> Yc[r]*z))); # B = Y K
      return [A, B];
    fi;
  od;
  return fail;
end;

SolveA := function(G, elts, ccs, a, b)
  # try all coprime (|H|,|K|) pairs from subgroup classes with |H| | a, |K| | b, smallest number of double cosets first
  local n, opts, cH, cK, H, K, res, o, g;
  n := Size(G); opts := [];
  for cH in ccs do for cK in ccs do
    H := Representative(cH); K := Representative(cK);
    if a mod Size(H) = 0 and b mod Size(K) = 0 and Gcd(Size(H), Size(K)) = 1 and Size(H)*Size(K) > 1 then
      Add(opts, [n/(Size(H)*Size(K)), H, K]);
    fi;
  od; od;
  Sort(opts, function(u,v) return u[1] < v[1]; end);
  for o in opts{[1..Minimum(Length(opts), 25)]} do
    for g in [1..3] do
      K := o[3]^Random(G);
      res := TryFactor(G, elts, a, b, o[2], K, 4);
      if res <> fail then return [res, Size(o[2]), Size(K), o[1]]; fi;
    od;
  od;
  return fail;
end;

RunGroup := function(name, G, AS, outf)
  local elts, ccs, n, results, a, b, r, A, B, ok, toL, deg, s, rinv;
  n := Size(G); elts := AsSSortedList(G); ccs := ConjugacyClassesSubgroups(G);
  deg := LargestMovedPoint(G);
  toL := p -> List([1..deg], i -> i^p - 1);
  results := rec();
  for a in AS do
    b := n/a;
    r := SolveA(G, elts, ccs, a, b);
    s := "direct";
    if r = fail then
      # (a,b) from a factorization (b,a): G = B'A' with |B'|=b,|A'|=a  =>  G = A'^-1 B'^-1
      rinv := SolveA(G, elts, ccs, b, a);
      if rinv <> fail then r := [[List(rinv[1][2], x->x^-1), List(rinv[1][1], x->x^-1)], rinv[2], rinv[3], rinv[4]]; s := "inverted"; fi;
    fi;
    if r = fail then
      Print(name, " a=", a, " b=", b, " NOT FOUND\n");
      results.(String(a)) := rec(a := a, b := b, found := false);
    else
      A := r[1][1]; B := r[1][2];
      ok := Length(Set(A)) = a and Length(Set(B)) = b and Size(Set(ListX(A, B, \*))) = n;
      Print(name, " a=", a, " b=", b, " ", s, " h=", r[2], " k=", r[3], " N=", r[4], " selfcheck=", ok, "\n");
      results.(String(a)) := rec(a := a, b := b, found := true, A := List(A, toL), B := List(B, toL));
    fi;
  od;
  FileString(outf, GapToJsonString(rec(name := name, order := n, gens := List(GeneratorsOfGroup(G), toL), results := results)));
end;
