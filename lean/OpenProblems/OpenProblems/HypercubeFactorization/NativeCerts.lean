import OpenProblems.HypercubeFactorization.Data3
import OpenProblems.HypercubeFactorization.Data4
import OpenProblems.HypercubeFactorization.Data5
import OpenProblems.HypercubeFactorization.Data6
import OpenProblems.HypercubeFactorization.Data7
import OpenProblems.HypercubeFactorization.Data8
import OpenProblems.HypercubeFactorization.Data9
import OpenProblems.HypercubeFactorization.Data10
import OpenProblems.HypercubeFactorization.Data11
import OpenProblems.HypercubeFactorization.Data12
import OpenProblems.HypercubeFactorization.Data13
import OpenProblems.HypercubeFactorization.Data14
import OpenProblems.HypercubeFactorization.Data15
import OpenProblems.HypercubeFactorization.Data16
import OpenProblems.HypercubeFactorization.Data17
import OpenProblems.HypercubeFactorization.Data18
import OpenProblems.HypercubeFactorization.Data19
import OpenProblems.HypercubeFactorization.Data20
import OpenProblems.HypercubeFactorization.Data21
import OpenProblems.HypercubeFactorization.Data22
import OpenProblems.HypercubeFactorization.Data23
import OpenProblems.HypercubeFactorization.Data24
import OpenProblems.HypercubeFactorization.Data25
import OpenProblems.HypercubeFactorization.Data26
import OpenProblems.HypercubeFactorization.Data27
import OpenProblems.HypercubeFactorization.Data28
import OpenProblems.HypercubeFactorization.Data29
import OpenProblems.HypercubeFactorization.Data30
import OpenProblems.HypercubeFactorization.Data31
import OpenProblems.HypercubeFactorization.Data32
import OpenProblems.HypercubeFactorization.Data33
import OpenProblems.HypercubeFactorization.Data34
import OpenProblems.HypercubeFactorization.Data35
import OpenProblems.HypercubeFactorization.Data36
import OpenProblems.HypercubeFactorization.Data37
import OpenProblems.HypercubeFactorization.Data38
import OpenProblems.HypercubeFactorization.Data39
import OpenProblems.HypercubeFactorization.Data40
import OpenProblems.HypercubeFactorization.Data41
import OpenProblems.HypercubeFactorization.Data42
import OpenProblems.HypercubeFactorization.Data43
import OpenProblems.HypercubeFactorization.Data44
import OpenProblems.HypercubeFactorization.Data45
import OpenProblems.HypercubeFactorization.Data46
import OpenProblems.HypercubeFactorization.Data47
import OpenProblems.HypercubeFactorization.Data48
import OpenProblems.HypercubeFactorization.Data49
import OpenProblems.HypercubeFactorization.Data50
import OpenProblems.HypercubeFactorization.Data51
import OpenProblems.HypercubeFactorization.Data52
import OpenProblems.HypercubeFactorization.Data53
import OpenProblems.HypercubeFactorization.Data54
import OpenProblems.HypercubeFactorization.Construction

/-! **Uses `native_decide`** (trusts the Lean compiler: axiom `Lean.ofReduceBool`).
The same Boolean checks as the kernel-checked `CertK*` modules, evaluated by compiled code. -/

namespace HypercubeFactorization

theorem native3 : (checkGlobal data3 && checkRange data3 0 3) = true := by native_decide
theorem goodR3_native : GoodR 3 3 := by
  have h := native3
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native4 : (checkGlobal data4 && checkRange data4 0 4) = true := by native_decide
theorem goodR4_native : GoodR 4 3 := by
  have h := native4
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native5 : (checkGlobal data5 && checkRange data5 0 5) = true := by native_decide
theorem goodR5_native : GoodR 5 3 := by
  have h := native5
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native6 : (checkGlobal data6 && checkRange data6 0 6) = true := by native_decide
theorem goodR6_native : GoodR 6 3 := by
  have h := native6
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native7 : (checkGlobal data7 && checkRange data7 0 7) = true := by native_decide
theorem goodR7_native : GoodR 7 3 := by
  have h := native7
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native8 : (checkGlobal data8 && checkRange data8 0 8) = true := by native_decide
theorem goodR8_native : GoodR 8 3 := by
  have h := native8
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native9 : (checkGlobal data9 && checkRange data9 0 9) = true := by native_decide
theorem goodR9_native : GoodR 9 3 := by
  have h := native9
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native10 : (checkGlobal data10 && checkRange data10 0 10) = true := by native_decide
theorem goodR10_native : GoodR 10 3 := by
  have h := native10
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native11 : (checkGlobal data11 && checkRange data11 0 11) = true := by native_decide
theorem goodR11_native : GoodR 11 3 := by
  have h := native11
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native12 : (checkGlobal data12 && checkRange data12 0 12) = true := by native_decide
theorem goodR12_native : GoodR 12 3 := by
  have h := native12
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native13 : (checkGlobal data13 && checkRange data13 0 13) = true := by native_decide
theorem goodR13_native : GoodR 13 3 := by
  have h := native13
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native14 : (checkGlobal data14 && checkRange data14 0 14) = true := by native_decide
theorem goodR14_native : GoodR 14 3 := by
  have h := native14
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native15 : (checkGlobal data15 && checkRange data15 0 15) = true := by native_decide
theorem goodR15_native : GoodR 15 3 := by
  have h := native15
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native16 : (checkGlobal data16 && checkRange data16 0 16) = true := by native_decide
theorem goodR16_native : GoodR 16 3 := by
  have h := native16
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native17 : (checkGlobal data17 && checkRange data17 0 17) = true := by native_decide
theorem goodR17_native : GoodR 17 3 := by
  have h := native17
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native18 : (checkGlobal data18 && checkRange data18 0 18) = true := by native_decide
theorem goodR18_native : GoodR 18 3 := by
  have h := native18
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native19 : (checkGlobal data19 && checkRange data19 0 19) = true := by native_decide
theorem goodR19_native : GoodR 19 3 := by
  have h := native19
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native20 : (checkGlobal data20 && checkRange data20 0 20) = true := by native_decide
theorem goodR20_native : GoodR 20 3 := by
  have h := native20
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native21 : (checkGlobal data21 && checkRange data21 0 21) = true := by native_decide
theorem goodR21_native : GoodR 21 3 := by
  have h := native21
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native22 : (checkGlobal data22 && checkRange data22 0 22) = true := by native_decide
theorem goodR22_native : GoodR 22 3 := by
  have h := native22
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native23 : (checkGlobal data23 && checkRange data23 0 23) = true := by native_decide
theorem goodR23_native : GoodR 23 3 := by
  have h := native23
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native24 : (checkGlobal data24 && checkRange data24 0 24) = true := by native_decide
theorem goodR24_native : GoodR 24 3 := by
  have h := native24
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native25 : (checkGlobal data25 && checkRange data25 0 25) = true := by native_decide
theorem goodR25_native : GoodR 25 3 := by
  have h := native25
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native26 : (checkGlobal data26 && checkRange data26 0 26) = true := by native_decide
theorem goodR26_native : GoodR 26 3 := by
  have h := native26
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native27 : (checkGlobal data27 && checkRange data27 0 27) = true := by native_decide
theorem goodR27_native : GoodR 27 3 := by
  have h := native27
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native28 : (checkGlobal data28 && checkRange data28 0 28) = true := by native_decide
theorem goodR28_native : GoodR 28 3 := by
  have h := native28
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native29 : (checkGlobal data29 && checkRange data29 0 29) = true := by native_decide
theorem goodR29_native : GoodR 29 3 := by
  have h := native29
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native30 : (checkGlobal data30 && checkRange data30 0 30) = true := by native_decide
theorem goodR30_native : GoodR 30 3 := by
  have h := native30
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native31 : (checkGlobal data31 && checkRange data31 0 31) = true := by native_decide
theorem goodR31_native : GoodR 31 3 := by
  have h := native31
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native32 : (checkGlobal data32 && checkRange data32 0 32) = true := by native_decide
theorem goodR32_native : GoodR 32 3 := by
  have h := native32
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native33 : (checkGlobal data33 && checkRange data33 0 33) = true := by native_decide
theorem goodR33_native : GoodR 33 3 := by
  have h := native33
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native34 : (checkGlobal data34 && checkRange data34 0 34) = true := by native_decide
theorem goodR34_native : GoodR 34 3 := by
  have h := native34
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native35 : (checkGlobal data35 && checkRange data35 0 35) = true := by native_decide
theorem goodR35_native : GoodR 35 3 := by
  have h := native35
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native36 : (checkGlobal data36 && checkRange data36 0 36) = true := by native_decide
theorem goodR36_native : GoodR 36 3 := by
  have h := native36
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native37 : (checkGlobal data37 && checkRange data37 0 37) = true := by native_decide
theorem goodR37_native : GoodR 37 3 := by
  have h := native37
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native38 : (checkGlobal data38 && checkRange data38 0 38) = true := by native_decide
theorem goodR38_native : GoodR 38 3 := by
  have h := native38
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native39 : (checkGlobal data39 && checkRange data39 0 39) = true := by native_decide
theorem goodR39_native : GoodR 39 3 := by
  have h := native39
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native40 : (checkGlobal data40 && checkRange data40 0 40) = true := by native_decide
theorem goodR40_native : GoodR 40 3 := by
  have h := native40
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native41 : (checkGlobal data41 && checkRange data41 0 41) = true := by native_decide
theorem goodR41_native : GoodR 41 3 := by
  have h := native41
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native42 : (checkGlobal data42 && checkRange data42 0 42) = true := by native_decide
theorem goodR42_native : GoodR 42 3 := by
  have h := native42
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native43 : (checkGlobal data43 && checkRange data43 0 43) = true := by native_decide
theorem goodR43_native : GoodR 43 3 := by
  have h := native43
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native44 : (checkGlobal data44 && checkRange data44 0 44) = true := by native_decide
theorem goodR44_native : GoodR 44 3 := by
  have h := native44
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native45 : (checkGlobal data45 && checkRange data45 0 45) = true := by native_decide
theorem goodR45_native : GoodR 45 3 := by
  have h := native45
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native46 : (checkGlobal data46 && checkRange data46 0 46) = true := by native_decide
theorem goodR46_native : GoodR 46 3 := by
  have h := native46
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native47 : (checkGlobal data47 && checkRange data47 0 47) = true := by native_decide
theorem goodR47_native : GoodR 47 3 := by
  have h := native47
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native48 : (checkGlobal data48 && checkRange data48 0 48) = true := by native_decide
theorem goodR48_native : GoodR 48 3 := by
  have h := native48
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native49 : (checkGlobal data49 && checkRange data49 0 49) = true := by native_decide
theorem goodR49_native : GoodR 49 3 := by
  have h := native49
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native50 : (checkGlobal data50 && checkRange data50 0 50) = true := by native_decide
theorem goodR50_native : GoodR 50 3 := by
  have h := native50
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native51 : (checkGlobal data51 && checkRange data51 0 51) = true := by native_decide
theorem goodR51_native : GoodR 51 3 := by
  have h := native51
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native52 : (checkGlobal data52 && checkRange data52 0 52) = true := by native_decide
theorem goodR52_native : GoodR 52 3 := by
  have h := native52
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native53 : (checkGlobal data53 && checkRange data53 0 53) = true := by native_decide
theorem goodR53_native : GoodR 53 3 := by
  have h := native53
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2
theorem native54 : (checkGlobal data54 && checkRange data54 0 54) = true := by native_decide
theorem goodR54_native : GoodR 54 3 := by
  have h := native54
  rw [Bool.and_eq_true] at h
  exact goodR_of_checkRange h.1 h.2

end HypercubeFactorization
