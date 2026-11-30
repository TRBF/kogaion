# V2: subgroup-order filters from the Table of Marks library (independent data source from MaximalSubgroupClassReps)
LoadPackage("tomlib");
names := ["L2(29)","L2(31)","A8","L3(4)","L2(37)","U4(2)","Sz(8)","L2(32)"];
for nm in names do
  t := TableOfMarks(nm);
  n := OrdersTom(t)[Length(OrdersTom(t))];
  ords := Set(OrdersTom(t));
  mx := List(MaximalSubgroupsTom(t)[1], i -> OrdersTom(t)[i]);
  G := UnderlyingGroup(t);
  cf := List(MaximalSubgroupsTom(t)[1], i -> Maximum(Concatenation([1], List(Filtered(CompositionSeries(RepresentativeTom(t,i)), x->true), x->1))));
  # max nonabelian composition factor order among maximal subgroups
  mcf := Maximum(List(MaximalSubgroupsTom(t)[1], function(i) local S, cs, l, k; S := RepresentativeTom(t,i); cs := CompositionSeries(S); l := [1];
           for k in [1..Length(cs)-1] do if not IsPrime(Size(cs[k])/Size(cs[k+1])) then Add(l, Size(cs[k])/Size(cs[k+1])); fi; od; return Maximum(l); end));
  D := DivisorsInt(n);
  R1 := Filtered(D, a -> not (a in ords) and not (n/a in ords));
  R2 := Filtered(D, a -> ForAll(mx, m -> m mod a <> 0 and m mod (n/a) <> 0));
  Print(nm, " n=", n, " simple=", IsSimple(G), " Size(G)=", Size(G), " maxorders=", SortedList(mx),
        " maxNonabCF=", mcf, "\n  no-subgroup-of-order-a-or-b (a<=sqrt n): ", Filtered(R1, a->a*a<=n),
        "\n  BGV-maximal-filter (a<=sqrt n): ", Filtered(R2, a->a*a<=n), "\n  R2 symmetric under a->n/a: ", Set(R2)=Set(List(R2, a->n/a)), "\n");
od;
QUIT;
