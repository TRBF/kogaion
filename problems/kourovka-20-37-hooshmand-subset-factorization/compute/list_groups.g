L := AllSmallNonabelianSimpleGroups([10001..200000]);;
for G in L do
  n := Size(G);
  mx := List(MaximalSubgroupClassReps(G), Size);
  Sort(mx);
  divs := Filtered(DivisorsInt(n), a -> a*a <= n);
  rem := Filtered(divs, a -> ForAll(mx, m -> m mod a <> 0 and m mod (n/a) <> 0));
  Print(n, " ", Collected(Factors(n)), " ", mx, " rem=", rem, " name=", Name(G), "\n");
od;
QUIT;
