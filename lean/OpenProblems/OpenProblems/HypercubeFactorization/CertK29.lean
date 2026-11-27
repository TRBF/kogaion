import OpenProblems.HypercubeFactorization.Data29
import OpenProblems.HypercubeFactorization.Construction

/-! Kernel-checked (`decide +kernel`, no `native_decide`) certificate for `d = 29`. -/

namespace HypercubeFactorization

set_option maxRecDepth 1000000
set_option maxHeartbeats 0

theorem global29 : checkGlobal data29 = true := by decide +kernel

theorem chunk29_0 : checkRange data29 0 7 = true := by decide +kernel
theorem chunk29_1 : checkRange data29 7 1 = true := by decide +kernel
theorem chunk29_2 : allR (checkPair data29 8) 0 8 = true := by decide +kernel
theorem chunk29_3 : allR (checkPair data29 9) 0 8 = true := by decide +kernel
theorem chunk29_4 : allR (checkPair data29 9) 8 1 = true := by decide +kernel
theorem chunk29_5 : allR (checkPair data29 10) 0 8 = true := by decide +kernel
theorem chunk29_6 : allR (checkPair data29 10) 8 2 = true := by decide +kernel
theorem chunk29_7 : allR (checkPair data29 11) 0 8 = true := by decide +kernel
theorem chunk29_8 : allR (checkPair data29 11) 8 3 = true := by decide +kernel
theorem chunk29_9 : allR (checkPair data29 12) 0 8 = true := by decide +kernel
theorem chunk29_10 : allR (checkPair data29 12) 8 3 = true := by decide +kernel
theorem chunk29_11 : allR (checkPair data29 12) 11 1 = true := by decide +kernel
theorem chunk29_12 : allR (checkPair data29 13) 0 8 = true := by decide +kernel
theorem chunk29_13 : allR (checkPair data29 13) 8 3 = true := by decide +kernel
theorem chunk29_14 : allR (checkPair data29 13) 11 2 = true := by decide +kernel
theorem chunk29_15 : allR (checkPair data29 14) 0 8 = true := by decide +kernel
theorem chunk29_16 : allR (checkPair data29 14) 8 3 = true := by decide +kernel
theorem chunk29_17 : allR (checkPair data29 14) 11 3 = true := by decide +kernel
theorem chunk29_18 : allR (checkPair data29 15) 0 8 = true := by decide +kernel
theorem chunk29_19 : allR (checkPair data29 15) 8 3 = true := by decide +kernel
theorem chunk29_20 : allR (checkPair data29 15) 11 3 = true := by decide +kernel
theorem chunk29_21 : allR (checkPair data29 15) 14 1 = true := by decide +kernel
theorem chunk29_22 : allR (checkPair data29 16) 0 8 = true := by decide +kernel
theorem chunk29_23 : allR (checkPair data29 16) 8 3 = true := by decide +kernel
theorem chunk29_24 : allR (checkPair data29 16) 11 3 = true := by decide +kernel
theorem chunk29_25 : allR (checkPair data29 16) 14 2 = true := by decide +kernel
theorem chunk29_26 : allR (checkPair data29 17) 0 8 = true := by decide +kernel
theorem chunk29_27 : allR (checkPair data29 17) 8 3 = true := by decide +kernel
theorem chunk29_28 : allR (checkPair data29 17) 11 3 = true := by decide +kernel
theorem chunk29_29 : allR (checkPair data29 17) 14 2 = true := by decide +kernel
theorem chunk29_30 : allR (checkPair data29 17) 16 1 = true := by decide +kernel
theorem chunk29_31 : allR (checkPair data29 18) 0 8 = true := by decide +kernel
theorem chunk29_32 : allR (checkPair data29 18) 8 3 = true := by decide +kernel
theorem chunk29_33 : allR (checkPair data29 18) 11 3 = true := by decide +kernel
theorem chunk29_34 : allR (checkPair data29 18) 14 2 = true := by decide +kernel
theorem chunk29_35 : allR (checkPair data29 18) 16 2 = true := by decide +kernel
theorem chunk29_36 : allR (checkPair data29 19) 0 8 = true := by decide +kernel
theorem chunk29_37 : allR (checkPair data29 19) 8 3 = true := by decide +kernel
theorem chunk29_38 : allR (checkPair data29 19) 11 3 = true := by decide +kernel
theorem chunk29_39 : allR (checkPair data29 19) 14 2 = true := by decide +kernel
theorem chunk29_40 : allR (checkPair data29 19) 16 2 = true := by decide +kernel
theorem chunk29_41 : allR (checkPair data29 19) 18 1 = true := by decide +kernel
theorem chunk29_42 : allR (checkPair data29 20) 0 8 = true := by decide +kernel
theorem chunk29_43 : allR (checkPair data29 20) 8 3 = true := by decide +kernel
theorem chunk29_44 : allR (checkPair data29 20) 11 3 = true := by decide +kernel
theorem chunk29_45 : allR (checkPair data29 20) 14 2 = true := by decide +kernel
theorem chunk29_46 : allR (checkPair data29 20) 16 2 = true := by decide +kernel
theorem chunk29_47 : allR (checkPair data29 20) 18 2 = true := by decide +kernel
theorem chunk29_48 : allR (checkPair data29 21) 0 8 = true := by decide +kernel
theorem chunk29_49 : allR (checkPair data29 21) 8 3 = true := by decide +kernel
theorem chunk29_50 : allR (checkPair data29 21) 11 3 = true := by decide +kernel
theorem chunk29_51 : allR (checkPair data29 21) 14 2 = true := by decide +kernel
theorem chunk29_52 : allR (checkPair data29 21) 16 2 = true := by decide +kernel
theorem chunk29_53 : allR (checkPair data29 21) 18 2 = true := by decide +kernel
theorem chunk29_54 : allR (checkPair data29 21) 20 1 = true := by decide +kernel
theorem chunk29_55 : allR (checkPair data29 22) 0 8 = true := by decide +kernel
theorem chunk29_56 : allR (checkPair data29 22) 8 3 = true := by decide +kernel
theorem chunk29_57 : allR (checkPair data29 22) 11 3 = true := by decide +kernel
theorem chunk29_58 : allR (checkPair data29 22) 14 2 = true := by decide +kernel
theorem chunk29_59 : allR (checkPair data29 22) 16 2 = true := by decide +kernel
theorem chunk29_60 : allR (checkPair data29 22) 18 2 = true := by decide +kernel
theorem chunk29_61 : allR (checkPair data29 22) 20 2 = true := by decide +kernel
theorem chunk29_62 : allR (checkPair data29 23) 0 8 = true := by decide +kernel
theorem chunk29_63 : allR (checkPair data29 23) 8 3 = true := by decide +kernel
theorem chunk29_64 : allR (checkPair data29 23) 11 3 = true := by decide +kernel
theorem chunk29_65 : allR (checkPair data29 23) 14 2 = true := by decide +kernel
theorem chunk29_66 : allR (checkPair data29 23) 16 2 = true := by decide +kernel
theorem chunk29_67 : allR (checkPair data29 23) 18 2 = true := by decide +kernel
theorem chunk29_68 : allR (checkPair data29 23) 20 2 = true := by decide +kernel
theorem chunk29_69 : allR (checkPair data29 23) 22 1 = true := by decide +kernel
theorem chunk29_70 : allR (checkPair data29 24) 0 8 = true := by decide +kernel
theorem chunk29_71 : allR (checkPair data29 24) 8 3 = true := by decide +kernel
theorem chunk29_72 : allR (checkPair data29 24) 11 3 = true := by decide +kernel
theorem chunk29_73 : allR (checkPair data29 24) 14 2 = true := by decide +kernel
theorem chunk29_74 : allR (checkPair data29 24) 16 2 = true := by decide +kernel
theorem chunk29_75 : allR (checkPair data29 24) 18 2 = true := by decide +kernel
theorem chunk29_76 : allR (checkPair data29 24) 20 2 = true := by decide +kernel
theorem chunk29_77 : allR (checkPair data29 24) 22 2 = true := by decide +kernel
theorem chunk29_78 : allR (checkPair data29 25) 0 8 = true := by decide +kernel
theorem chunk29_79 : allR (checkPair data29 25) 8 3 = true := by decide +kernel
theorem chunk29_80 : allR (checkPair data29 25) 11 3 = true := by decide +kernel
theorem chunk29_81 : allR (checkPair data29 25) 14 2 = true := by decide +kernel
theorem chunk29_82 : allR (checkPair data29 25) 16 2 = true := by decide +kernel
theorem chunk29_83 : allR (checkPair data29 25) 18 2 = true := by decide +kernel
theorem chunk29_84 : allR (checkPair data29 25) 20 2 = true := by decide +kernel
theorem chunk29_85 : allR (checkPair data29 25) 22 2 = true := by decide +kernel
theorem chunk29_86 : allR (checkPair data29 25) 24 1 = true := by decide +kernel
theorem chunk29_87 : allR (checkPair data29 26) 0 8 = true := by decide +kernel
theorem chunk29_88 : allR (checkPair data29 26) 8 3 = true := by decide +kernel
theorem chunk29_89 : allR (checkPair data29 26) 11 3 = true := by decide +kernel
theorem chunk29_90 : allR (checkPair data29 26) 14 2 = true := by decide +kernel
theorem chunk29_91 : allR (checkPair data29 26) 16 2 = true := by decide +kernel
theorem chunk29_92 : allR (checkPair data29 26) 18 2 = true := by decide +kernel
theorem chunk29_93 : allR (checkPair data29 26) 20 2 = true := by decide +kernel
theorem chunk29_94 : allR (checkPair data29 26) 22 2 = true := by decide +kernel
theorem chunk29_95 : allR (checkPair data29 26) 24 2 = true := by decide +kernel
theorem chunk29_96 : allR (checkPair data29 27) 0 8 = true := by decide +kernel
theorem chunk29_97 : allR (checkPair data29 27) 8 3 = true := by decide +kernel
theorem chunk29_98 : allR (checkPair data29 27) 11 3 = true := by decide +kernel
theorem chunk29_99 : allR (checkPair data29 27) 14 2 = true := by decide +kernel
theorem chunk29_100 : allR (checkPair data29 27) 16 2 = true := by decide +kernel
theorem chunk29_101 : allR (checkPair data29 27) 18 2 = true := by decide +kernel
theorem chunk29_102 : allR (checkPair data29 27) 20 2 = true := by decide +kernel
theorem chunk29_103 : allR (checkPair data29 27) 22 2 = true := by decide +kernel
theorem chunk29_104 : allR (checkPair data29 27) 24 2 = true := by decide +kernel
theorem chunk29_105 : allR (checkPair data29 27) 26 1 = true := by decide +kernel
theorem chunk29_106 : allR (checkPair data29 28) 0 8 = true := by decide +kernel
theorem chunk29_107 : allR (checkPair data29 28) 8 3 = true := by decide +kernel
theorem chunk29_108 : allR (checkPair data29 28) 11 3 = true := by decide +kernel
theorem chunk29_109 : allR (checkPair data29 28) 14 2 = true := by decide +kernel
theorem chunk29_110 : allR (checkPair data29 28) 16 2 = true := by decide +kernel
theorem chunk29_111 : allR (checkPair data29 28) 18 2 = true := by decide +kernel
theorem chunk29_112 : allR (checkPair data29 28) 20 2 = true := by decide +kernel
theorem chunk29_113 : allR (checkPair data29 28) 22 2 = true := by decide +kernel
theorem chunk29_114 : allR (checkPair data29 28) 24 2 = true := by decide +kernel
theorem chunk29_115 : allR (checkPair data29 28) 26 1 = true := by decide +kernel
theorem chunk29_116 : allR (checkPair data29 28) 27 1 = true := by decide +kernel

theorem all29 : checkRange data29 0 29 = true := (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_zero data29) chunk29_0) chunk29_1) (checkRange_one (D := data29) (s3 := 8) chunk29_2)) (checkRange_one (D := data29) (s3 := 9) (allR_append chunk29_3 chunk29_4))) (checkRange_one (D := data29) (s3 := 10) (allR_append chunk29_5 chunk29_6))) (checkRange_one (D := data29) (s3 := 11) (allR_append chunk29_7 chunk29_8))) (checkRange_one (D := data29) (s3 := 12) (allR_append (allR_append chunk29_9 chunk29_10) chunk29_11))) (checkRange_one (D := data29) (s3 := 13) (allR_append (allR_append chunk29_12 chunk29_13) chunk29_14))) (checkRange_one (D := data29) (s3 := 14) (allR_append (allR_append chunk29_15 chunk29_16) chunk29_17))) (checkRange_one (D := data29) (s3 := 15) (allR_append (allR_append (allR_append chunk29_18 chunk29_19) chunk29_20) chunk29_21))) (checkRange_one (D := data29) (s3 := 16) (allR_append (allR_append (allR_append chunk29_22 chunk29_23) chunk29_24) chunk29_25))) (checkRange_one (D := data29) (s3 := 17) (allR_append (allR_append (allR_append (allR_append chunk29_26 chunk29_27) chunk29_28) chunk29_29) chunk29_30))) (checkRange_one (D := data29) (s3 := 18) (allR_append (allR_append (allR_append (allR_append chunk29_31 chunk29_32) chunk29_33) chunk29_34) chunk29_35))) (checkRange_one (D := data29) (s3 := 19) (allR_append (allR_append (allR_append (allR_append (allR_append chunk29_36 chunk29_37) chunk29_38) chunk29_39) chunk29_40) chunk29_41))) (checkRange_one (D := data29) (s3 := 20) (allR_append (allR_append (allR_append (allR_append (allR_append chunk29_42 chunk29_43) chunk29_44) chunk29_45) chunk29_46) chunk29_47))) (checkRange_one (D := data29) (s3 := 21) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk29_48 chunk29_49) chunk29_50) chunk29_51) chunk29_52) chunk29_53) chunk29_54))) (checkRange_one (D := data29) (s3 := 22) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk29_55 chunk29_56) chunk29_57) chunk29_58) chunk29_59) chunk29_60) chunk29_61))) (checkRange_one (D := data29) (s3 := 23) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk29_62 chunk29_63) chunk29_64) chunk29_65) chunk29_66) chunk29_67) chunk29_68) chunk29_69))) (checkRange_one (D := data29) (s3 := 24) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk29_70 chunk29_71) chunk29_72) chunk29_73) chunk29_74) chunk29_75) chunk29_76) chunk29_77))) (checkRange_one (D := data29) (s3 := 25) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk29_78 chunk29_79) chunk29_80) chunk29_81) chunk29_82) chunk29_83) chunk29_84) chunk29_85) chunk29_86))) (checkRange_one (D := data29) (s3 := 26) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk29_87 chunk29_88) chunk29_89) chunk29_90) chunk29_91) chunk29_92) chunk29_93) chunk29_94) chunk29_95))) (checkRange_one (D := data29) (s3 := 27) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk29_96 chunk29_97) chunk29_98) chunk29_99) chunk29_100) chunk29_101) chunk29_102) chunk29_103) chunk29_104) chunk29_105))) (checkRange_one (D := data29) (s3 := 28) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk29_106 chunk29_107) chunk29_108) chunk29_109) chunk29_110) chunk29_111) chunk29_112) chunk29_113) chunk29_114) chunk29_115) chunk29_116)))

/-- `Q_29` has a 1-factorization in which every union of 3 distinct factors is connected (kernel-checked). -/
theorem goodR29 : GoodR 29 3 := goodR_of_checkRange global29 all29

end HypercubeFactorization
