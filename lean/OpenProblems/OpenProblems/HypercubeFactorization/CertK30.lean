import OpenProblems.HypercubeFactorization.Data30
import OpenProblems.HypercubeFactorization.Construction

/-! Kernel-checked (`decide +kernel`, no `native_decide`) certificate for `d = 30`. -/

namespace HypercubeFactorization

set_option maxRecDepth 1000000
set_option maxHeartbeats 0

theorem global30 : checkGlobal data30 = true := by decide +kernel

theorem chunk30_0 : checkRange data30 0 7 = true := by decide +kernel
theorem chunk30_1 : checkRange data30 7 1 = true := by decide +kernel
theorem chunk30_2 : allR (checkPair data30 8) 0 8 = true := by decide +kernel
theorem chunk30_3 : allR (checkPair data30 9) 0 8 = true := by decide +kernel
theorem chunk30_4 : allR (checkPair data30 9) 8 1 = true := by decide +kernel
theorem chunk30_5 : allR (checkPair data30 10) 0 8 = true := by decide +kernel
theorem chunk30_6 : allR (checkPair data30 10) 8 2 = true := by decide +kernel
theorem chunk30_7 : allR (checkPair data30 11) 0 8 = true := by decide +kernel
theorem chunk30_8 : allR (checkPair data30 11) 8 3 = true := by decide +kernel
theorem chunk30_9 : allR (checkPair data30 12) 0 8 = true := by decide +kernel
theorem chunk30_10 : allR (checkPair data30 12) 8 3 = true := by decide +kernel
theorem chunk30_11 : allR (checkPair data30 12) 11 1 = true := by decide +kernel
theorem chunk30_12 : allR (checkPair data30 13) 0 8 = true := by decide +kernel
theorem chunk30_13 : allR (checkPair data30 13) 8 3 = true := by decide +kernel
theorem chunk30_14 : allR (checkPair data30 13) 11 2 = true := by decide +kernel
theorem chunk30_15 : allR (checkPair data30 14) 0 8 = true := by decide +kernel
theorem chunk30_16 : allR (checkPair data30 14) 8 3 = true := by decide +kernel
theorem chunk30_17 : allR (checkPair data30 14) 11 3 = true := by decide +kernel
theorem chunk30_18 : allR (checkPair data30 15) 0 8 = true := by decide +kernel
theorem chunk30_19 : allR (checkPair data30 15) 8 3 = true := by decide +kernel
theorem chunk30_20 : allR (checkPair data30 15) 11 3 = true := by decide +kernel
theorem chunk30_21 : allR (checkPair data30 15) 14 1 = true := by decide +kernel
theorem chunk30_22 : allR (checkPair data30 16) 0 8 = true := by decide +kernel
theorem chunk30_23 : allR (checkPair data30 16) 8 3 = true := by decide +kernel
theorem chunk30_24 : allR (checkPair data30 16) 11 3 = true := by decide +kernel
theorem chunk30_25 : allR (checkPair data30 16) 14 2 = true := by decide +kernel
theorem chunk30_26 : allR (checkPair data30 17) 0 8 = true := by decide +kernel
theorem chunk30_27 : allR (checkPair data30 17) 8 3 = true := by decide +kernel
theorem chunk30_28 : allR (checkPair data30 17) 11 3 = true := by decide +kernel
theorem chunk30_29 : allR (checkPair data30 17) 14 2 = true := by decide +kernel
theorem chunk30_30 : allR (checkPair data30 17) 16 1 = true := by decide +kernel
theorem chunk30_31 : allR (checkPair data30 18) 0 8 = true := by decide +kernel
theorem chunk30_32 : allR (checkPair data30 18) 8 3 = true := by decide +kernel
theorem chunk30_33 : allR (checkPair data30 18) 11 3 = true := by decide +kernel
theorem chunk30_34 : allR (checkPair data30 18) 14 2 = true := by decide +kernel
theorem chunk30_35 : allR (checkPair data30 18) 16 2 = true := by decide +kernel
theorem chunk30_36 : allR (checkPair data30 19) 0 8 = true := by decide +kernel
theorem chunk30_37 : allR (checkPair data30 19) 8 3 = true := by decide +kernel
theorem chunk30_38 : allR (checkPair data30 19) 11 3 = true := by decide +kernel
theorem chunk30_39 : allR (checkPair data30 19) 14 2 = true := by decide +kernel
theorem chunk30_40 : allR (checkPair data30 19) 16 2 = true := by decide +kernel
theorem chunk30_41 : allR (checkPair data30 19) 18 1 = true := by decide +kernel
theorem chunk30_42 : allR (checkPair data30 20) 0 8 = true := by decide +kernel
theorem chunk30_43 : allR (checkPair data30 20) 8 3 = true := by decide +kernel
theorem chunk30_44 : allR (checkPair data30 20) 11 3 = true := by decide +kernel
theorem chunk30_45 : allR (checkPair data30 20) 14 2 = true := by decide +kernel
theorem chunk30_46 : allR (checkPair data30 20) 16 2 = true := by decide +kernel
theorem chunk30_47 : allR (checkPair data30 20) 18 2 = true := by decide +kernel
theorem chunk30_48 : allR (checkPair data30 21) 0 8 = true := by decide +kernel
theorem chunk30_49 : allR (checkPair data30 21) 8 3 = true := by decide +kernel
theorem chunk30_50 : allR (checkPair data30 21) 11 3 = true := by decide +kernel
theorem chunk30_51 : allR (checkPair data30 21) 14 2 = true := by decide +kernel
theorem chunk30_52 : allR (checkPair data30 21) 16 2 = true := by decide +kernel
theorem chunk30_53 : allR (checkPair data30 21) 18 2 = true := by decide +kernel
theorem chunk30_54 : allR (checkPair data30 21) 20 1 = true := by decide +kernel
theorem chunk30_55 : allR (checkPair data30 22) 0 8 = true := by decide +kernel
theorem chunk30_56 : allR (checkPair data30 22) 8 3 = true := by decide +kernel
theorem chunk30_57 : allR (checkPair data30 22) 11 3 = true := by decide +kernel
theorem chunk30_58 : allR (checkPair data30 22) 14 2 = true := by decide +kernel
theorem chunk30_59 : allR (checkPair data30 22) 16 2 = true := by decide +kernel
theorem chunk30_60 : allR (checkPair data30 22) 18 2 = true := by decide +kernel
theorem chunk30_61 : allR (checkPair data30 22) 20 2 = true := by decide +kernel
theorem chunk30_62 : allR (checkPair data30 23) 0 8 = true := by decide +kernel
theorem chunk30_63 : allR (checkPair data30 23) 8 3 = true := by decide +kernel
theorem chunk30_64 : allR (checkPair data30 23) 11 3 = true := by decide +kernel
theorem chunk30_65 : allR (checkPair data30 23) 14 2 = true := by decide +kernel
theorem chunk30_66 : allR (checkPair data30 23) 16 2 = true := by decide +kernel
theorem chunk30_67 : allR (checkPair data30 23) 18 2 = true := by decide +kernel
theorem chunk30_68 : allR (checkPair data30 23) 20 2 = true := by decide +kernel
theorem chunk30_69 : allR (checkPair data30 23) 22 1 = true := by decide +kernel
theorem chunk30_70 : allR (checkPair data30 24) 0 8 = true := by decide +kernel
theorem chunk30_71 : allR (checkPair data30 24) 8 3 = true := by decide +kernel
theorem chunk30_72 : allR (checkPair data30 24) 11 3 = true := by decide +kernel
theorem chunk30_73 : allR (checkPair data30 24) 14 2 = true := by decide +kernel
theorem chunk30_74 : allR (checkPair data30 24) 16 2 = true := by decide +kernel
theorem chunk30_75 : allR (checkPair data30 24) 18 2 = true := by decide +kernel
theorem chunk30_76 : allR (checkPair data30 24) 20 2 = true := by decide +kernel
theorem chunk30_77 : allR (checkPair data30 24) 22 2 = true := by decide +kernel
theorem chunk30_78 : allR (checkPair data30 25) 0 8 = true := by decide +kernel
theorem chunk30_79 : allR (checkPair data30 25) 8 3 = true := by decide +kernel
theorem chunk30_80 : allR (checkPair data30 25) 11 3 = true := by decide +kernel
theorem chunk30_81 : allR (checkPair data30 25) 14 2 = true := by decide +kernel
theorem chunk30_82 : allR (checkPair data30 25) 16 2 = true := by decide +kernel
theorem chunk30_83 : allR (checkPair data30 25) 18 2 = true := by decide +kernel
theorem chunk30_84 : allR (checkPair data30 25) 20 2 = true := by decide +kernel
theorem chunk30_85 : allR (checkPair data30 25) 22 2 = true := by decide +kernel
theorem chunk30_86 : allR (checkPair data30 25) 24 1 = true := by decide +kernel
theorem chunk30_87 : allR (checkPair data30 26) 0 8 = true := by decide +kernel
theorem chunk30_88 : allR (checkPair data30 26) 8 3 = true := by decide +kernel
theorem chunk30_89 : allR (checkPair data30 26) 11 3 = true := by decide +kernel
theorem chunk30_90 : allR (checkPair data30 26) 14 2 = true := by decide +kernel
theorem chunk30_91 : allR (checkPair data30 26) 16 2 = true := by decide +kernel
theorem chunk30_92 : allR (checkPair data30 26) 18 2 = true := by decide +kernel
theorem chunk30_93 : allR (checkPair data30 26) 20 2 = true := by decide +kernel
theorem chunk30_94 : allR (checkPair data30 26) 22 2 = true := by decide +kernel
theorem chunk30_95 : allR (checkPair data30 26) 24 2 = true := by decide +kernel
theorem chunk30_96 : allR (checkPair data30 27) 0 8 = true := by decide +kernel
theorem chunk30_97 : allR (checkPair data30 27) 8 3 = true := by decide +kernel
theorem chunk30_98 : allR (checkPair data30 27) 11 3 = true := by decide +kernel
theorem chunk30_99 : allR (checkPair data30 27) 14 2 = true := by decide +kernel
theorem chunk30_100 : allR (checkPair data30 27) 16 2 = true := by decide +kernel
theorem chunk30_101 : allR (checkPair data30 27) 18 2 = true := by decide +kernel
theorem chunk30_102 : allR (checkPair data30 27) 20 2 = true := by decide +kernel
theorem chunk30_103 : allR (checkPair data30 27) 22 2 = true := by decide +kernel
theorem chunk30_104 : allR (checkPair data30 27) 24 2 = true := by decide +kernel
theorem chunk30_105 : allR (checkPair data30 27) 26 1 = true := by decide +kernel
theorem chunk30_106 : allR (checkPair data30 28) 0 8 = true := by decide +kernel
theorem chunk30_107 : allR (checkPair data30 28) 8 3 = true := by decide +kernel
theorem chunk30_108 : allR (checkPair data30 28) 11 3 = true := by decide +kernel
theorem chunk30_109 : allR (checkPair data30 28) 14 2 = true := by decide +kernel
theorem chunk30_110 : allR (checkPair data30 28) 16 2 = true := by decide +kernel
theorem chunk30_111 : allR (checkPair data30 28) 18 2 = true := by decide +kernel
theorem chunk30_112 : allR (checkPair data30 28) 20 2 = true := by decide +kernel
theorem chunk30_113 : allR (checkPair data30 28) 22 2 = true := by decide +kernel
theorem chunk30_114 : allR (checkPair data30 28) 24 2 = true := by decide +kernel
theorem chunk30_115 : allR (checkPair data30 28) 26 1 = true := by decide +kernel
theorem chunk30_116 : allR (checkPair data30 28) 27 1 = true := by decide +kernel
theorem chunk30_117 : allR (checkPair data30 29) 0 8 = true := by decide +kernel
theorem chunk30_118 : allR (checkPair data30 29) 8 3 = true := by decide +kernel
theorem chunk30_119 : allR (checkPair data30 29) 11 3 = true := by decide +kernel
theorem chunk30_120 : allR (checkPair data30 29) 14 2 = true := by decide +kernel
theorem chunk30_121 : allR (checkPair data30 29) 16 2 = true := by decide +kernel
theorem chunk30_122 : allR (checkPair data30 29) 18 2 = true := by decide +kernel
theorem chunk30_123 : allR (checkPair data30 29) 20 2 = true := by decide +kernel
theorem chunk30_124 : allR (checkPair data30 29) 22 2 = true := by decide +kernel
theorem chunk30_125 : allR (checkPair data30 29) 24 2 = true := by decide +kernel
theorem chunk30_126 : allR (checkPair data30 29) 26 1 = true := by decide +kernel
theorem chunk30_127 : allR (checkPair data30 29) 27 1 = true := by decide +kernel
theorem chunk30_128 : allR (checkPair data30 29) 28 1 = true := by decide +kernel

theorem all30 : checkRange data30 0 30 = true := (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_zero data30) chunk30_0) chunk30_1) (checkRange_one (D := data30) (s3 := 8) chunk30_2)) (checkRange_one (D := data30) (s3 := 9) (allR_append chunk30_3 chunk30_4))) (checkRange_one (D := data30) (s3 := 10) (allR_append chunk30_5 chunk30_6))) (checkRange_one (D := data30) (s3 := 11) (allR_append chunk30_7 chunk30_8))) (checkRange_one (D := data30) (s3 := 12) (allR_append (allR_append chunk30_9 chunk30_10) chunk30_11))) (checkRange_one (D := data30) (s3 := 13) (allR_append (allR_append chunk30_12 chunk30_13) chunk30_14))) (checkRange_one (D := data30) (s3 := 14) (allR_append (allR_append chunk30_15 chunk30_16) chunk30_17))) (checkRange_one (D := data30) (s3 := 15) (allR_append (allR_append (allR_append chunk30_18 chunk30_19) chunk30_20) chunk30_21))) (checkRange_one (D := data30) (s3 := 16) (allR_append (allR_append (allR_append chunk30_22 chunk30_23) chunk30_24) chunk30_25))) (checkRange_one (D := data30) (s3 := 17) (allR_append (allR_append (allR_append (allR_append chunk30_26 chunk30_27) chunk30_28) chunk30_29) chunk30_30))) (checkRange_one (D := data30) (s3 := 18) (allR_append (allR_append (allR_append (allR_append chunk30_31 chunk30_32) chunk30_33) chunk30_34) chunk30_35))) (checkRange_one (D := data30) (s3 := 19) (allR_append (allR_append (allR_append (allR_append (allR_append chunk30_36 chunk30_37) chunk30_38) chunk30_39) chunk30_40) chunk30_41))) (checkRange_one (D := data30) (s3 := 20) (allR_append (allR_append (allR_append (allR_append (allR_append chunk30_42 chunk30_43) chunk30_44) chunk30_45) chunk30_46) chunk30_47))) (checkRange_one (D := data30) (s3 := 21) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk30_48 chunk30_49) chunk30_50) chunk30_51) chunk30_52) chunk30_53) chunk30_54))) (checkRange_one (D := data30) (s3 := 22) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk30_55 chunk30_56) chunk30_57) chunk30_58) chunk30_59) chunk30_60) chunk30_61))) (checkRange_one (D := data30) (s3 := 23) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk30_62 chunk30_63) chunk30_64) chunk30_65) chunk30_66) chunk30_67) chunk30_68) chunk30_69))) (checkRange_one (D := data30) (s3 := 24) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk30_70 chunk30_71) chunk30_72) chunk30_73) chunk30_74) chunk30_75) chunk30_76) chunk30_77))) (checkRange_one (D := data30) (s3 := 25) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk30_78 chunk30_79) chunk30_80) chunk30_81) chunk30_82) chunk30_83) chunk30_84) chunk30_85) chunk30_86))) (checkRange_one (D := data30) (s3 := 26) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk30_87 chunk30_88) chunk30_89) chunk30_90) chunk30_91) chunk30_92) chunk30_93) chunk30_94) chunk30_95))) (checkRange_one (D := data30) (s3 := 27) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk30_96 chunk30_97) chunk30_98) chunk30_99) chunk30_100) chunk30_101) chunk30_102) chunk30_103) chunk30_104) chunk30_105))) (checkRange_one (D := data30) (s3 := 28) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk30_106 chunk30_107) chunk30_108) chunk30_109) chunk30_110) chunk30_111) chunk30_112) chunk30_113) chunk30_114) chunk30_115) chunk30_116))) (checkRange_one (D := data30) (s3 := 29) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk30_117 chunk30_118) chunk30_119) chunk30_120) chunk30_121) chunk30_122) chunk30_123) chunk30_124) chunk30_125) chunk30_126) chunk30_127) chunk30_128)))

/-- `Q_30` has a 1-factorization in which every union of 3 distinct factors is connected (kernel-checked). -/
theorem goodR30 : GoodR 30 3 := goodR_of_checkRange global30 all30

end HypercubeFactorization
