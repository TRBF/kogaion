# Workaround for a bug found in ClassicalMaximals 1.1 (ClassicalMaximals.gi, epsilon = -1 branch of the
# non-degenerate C1 subgroups of Omega^-_n(q)): both Add() calls pass epsilon_0 = 1, so the stabilisers
# of non-degenerate even-dimensional subspaces of MINUS type (O_i^-(q) _|_ O_{n-i}^+(q), i < n/2) are never
# returned (and the + type one is returned twice / even when it is not maximal).
# MinusTypeMissing(n, q) returns the missing subgroups OmegaStabilizerOfNonDegenerateSubspace(-1, n, q, -1, i).
MinusTypeMissing := function(n, q)
  local m, i, res;
  m := QuoInt(n, 2); res := [];
  for i in 2*[1..QuoInt(m,2)] do
    if i < m and (n <> 6 or q <> 2) then
      Add(res, OmegaStabilizerOfNonDegenerateSubspace(-1, n, q, -1, i));
    fi;
  od;
  return res;
end;
