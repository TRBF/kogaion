Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/verification_compute/vlib.g");
groups := [ ["A5", AlternatingGroup(5), 3], ["L3(2)", PSL(3,2), 3], ["A6", AlternatingGroup(6), 5],
            ["L2(11)", PSL(2,11), 4], ["M11", MathieuGroup(11), 5], ["U4(2)", PSp(4,3), 5],
            ["A7", AlternatingGroup(7), 5], ["A8=L4(2)", AlternatingGroup(8), 6], ["L3(3)", PSL(3,3), 4],
            ["U3(3)", PSU(3,3), 4], ["L3(4)", PSL(3,4), 9] ];
for e in groups do
  G := e[2];
  mx := MaximalSubgroupClassReps(G);
  Print("GROUP ", e[1], " |G|=", Size(G), " nmax=", Length(mx), " expected(ATLAS)=", e[3], "\n");
  for H in mx do
    P := Image(FactorCosetAction(G, H));
    r := CheckDeltaSquared(P, "exhaustive", 0);
    Report(Concatenation(e[1], " H|=", String(Size(H))), P, r);
    if Size(G) <= 700 then Print("   full product set |D*D|,|G|,|D| = ", FullProductSet(P), "\n"); fi;
  od;
od;
QUIT;
