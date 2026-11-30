# L_n(q) on points of PG(n-1,q) (H = P1; P_{n-1} is its image under inverse-transpose, same result).
Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/verification_compute/vlib.g");
cases := [ [4,2],[4,3],[4,4],[4,5],[5,2],[5,3],[6,2],[7,2],[4,9],[8,2] ];
for nq in cases do
  n := nq[1]; q := nq[2];
  t0 := Runtime();
  P := Action(SL(n,q), NormedRowVectors(GF(q)^n), OnLines);
  r := CheckDeltaSquared(P, "random", 20000);
  Report(Concatenation("L", String(n), "(", String(q), ") P1"), P, r);
  sq := FindSquareClass(P, r.ccl, 3000);
  Print("   single class C with G={1}uC^2 (order,|C|): ", sq, "  time=", Runtime()-t0, "ms\n");
od;
QUIT;
