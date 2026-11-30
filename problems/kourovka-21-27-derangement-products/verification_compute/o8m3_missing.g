# O8-(3): ClassicalMaximals 1.1 (+minusfix) returns one class twice in two places (see cm_audit.out):
#  4~5: O7(3)-type (stabiliser of a nonsingular point), 7~8: order 1244160 (S4xU4(2).2-type).
# (A) direct, character-free test of BOTH nonsingular-point actions (Q(v) = 1 and Q(v) = -1), degree 1107 each.
# (B) character-theoretic test (own code) of ctbllib subgroups O7(3).2, O8-(3)M3, S4xU4(2).2, O8-(3)M8 via stored fusions.
Read("/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/verification_compute/vlib.g");
L := Omega(-1, 8, 3); F := GF(3); Q := InvariantQuadraticForm(L).matrix;
for val in [One(F), -One(F)] do
  v := First(NormedRowVectors(F^8), w -> w*Q*w = val);
  orb := Orbit(L, v, OnLines);
  P := Action(L, orb, OnLines);
  r := CheckDeltaSquared(P, "random", 20000);
  Report(Concatenation("O8-(3) on nonsingular points Q(v)=", String(val)), P, r);
od;
t := CharacterTable("O8-(3)");
irr := List(Irr(t), ValuesOfClassFunction); sz := SizesConjugacyClasses(t);
for s in ["O7(3).2", "O8-(3)M3", "S4xU4(2).2", "O8-(3)M8"] do
  h := CharacterTable(s);
  pi := ValuesOfClassFunction(Induced(h, t, [TrivialCharacter(h)])[1]);
  D := Filtered([1..Length(pi)], i -> pi[i] = 0);
  S := List(irr, chi -> Sum(D, i -> sz[i]*chi[i]));
  N := List([1..Length(sz)], k -> Sum([1..Length(irr)], c -> S[c]^2*ComplexConjugate(irr[c][k])/irr[c][1]) / Size(t));
  Print("CTBL O8-(3) ", s, " index=", Size(t)/Size(h), " delta=", Sum(sz{D})/Size(t),
        " allInt=", ForAll(N, IsInt), " minN>0=", ForAll(N, x -> x > 0), "\n");
od;
QUIT;
