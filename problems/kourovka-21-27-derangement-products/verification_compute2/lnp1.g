# P1 action of L_n(q) = natural action on projective points; derangement = no fixed point. Character-free.
Read("lib.g");
SetPrintFormattingStatus("*stdout*", false);
for pr in [[6,2],[7,2],[8,2],[4,3],[5,2]] do
  n := pr[1]; q := pr[2];
  P := Action(SL(n,q), NormedRowVectors(GF(q)^n), OnLines);
  ccl := ConjugacyClasses(P);
  w := Witness(P, 3000);
  d := DeltaP(P);
  s := FindSingleClass(P, 400);
  Print("P1 L", n, "(", q, ") deg=", NrMovedPoints(P), " ncl=", Length(ccl), " delta=", d, " (", Float(d), ") unwitnessed=", Length(w.bad), " singleclass=", s, "\n");
od;
QUIT;
