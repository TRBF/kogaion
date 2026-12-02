# Independent check of N(g) via GAP's ClassMultiplicationCoefficient (sum over pairs of derangement classes),
# compared with the S_chi formula. Permutation character from ctbllib Maxes fusion.
SetPrintFormattingStatus("*stdout*", false);
Chk := function(gname, hname)
  local t, s, pi, D, sz, N1, N2, irr, S, k, ex;
  t := CharacterTable(gname); s := CharacterTable(hname);
  pi := ValuesOfClassFunction(Induced(s, t, [TrivialCharacter(s)])[1]);
  D := Filtered([1..Length(pi)], i -> pi[i] = 0); sz := SizesConjugacyClasses(t);
  N1 := List([1..NrConjugacyClasses(t)], k -> Sum(D, i -> Sum(D, j -> ClassMultiplicationCoefficient(t, i, j, k))));
  irr := List(Irr(t), ValuesOfClassFunction);
  S := List(irr, chi -> Sum(D, i -> sz[i]*chi[i]));
  N2 := List([1..NrConjugacyClasses(t)], k -> Sum([1..Length(irr)], c -> S[c]^2*GaloisCyc(irr[c][k],-1)/irr[c][1])/Size(t));
  ex := Sum(sz{D})^2/Size(t);
  Print(gname, " on ", hname, " delta=", Sum(sz{D})/Size(t), " equal=", N1 = N2, " minN=", Minimum(N1), " minratio(g<>1)=", Float(Minimum(N1{[2..Length(N1)]})/ex), "\n");
end;
Chk("2F4(2)'", "2^2.2^8:s3");
Chk("L4(3)", "3^3:L3(3)");
Chk("L5(2)", "2^4:a8");
Chk("U4(2)", "3^3:S4`");
Chk("A5", "a4"); Chk("L3(2)", "Symm(4)"); Chk("A6", "A5"); Chk("L2(11)", "A5"); Chk("M11", "A6.2_3");
QUIT;
