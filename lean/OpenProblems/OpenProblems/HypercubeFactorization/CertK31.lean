import OpenProblems.HypercubeFactorization.Data31
import OpenProblems.HypercubeFactorization.Construction

/-! Kernel-checked (`decide +kernel`, no `native_decide`) certificate for `d = 31`. -/

namespace HypercubeFactorization

set_option maxRecDepth 1000000
set_option maxHeartbeats 0

theorem global31 : checkGlobal data31 = true := by decide +kernel

theorem chunk31_0 : checkRange data31 0 7 = true := by decide +kernel
theorem chunk31_1 : checkRange data31 7 1 = true := by decide +kernel
theorem chunk31_2 : allR (checkPair data31 8) 0 8 = true := by decide +kernel
theorem chunk31_3 : allR (checkPair data31 9) 0 8 = true := by decide +kernel
theorem chunk31_4 : allR (checkPair data31 9) 8 1 = true := by decide +kernel
theorem chunk31_5 : allR (checkPair data31 10) 0 8 = true := by decide +kernel
theorem chunk31_6 : allR (checkPair data31 10) 8 2 = true := by decide +kernel
theorem chunk31_7 : allR (checkPair data31 11) 0 8 = true := by decide +kernel
theorem chunk31_8 : allR (checkPair data31 11) 8 3 = true := by decide +kernel
theorem chunk31_9 : allR (checkPair data31 12) 0 8 = true := by decide +kernel
theorem chunk31_10 : allR (checkPair data31 12) 8 3 = true := by decide +kernel
theorem chunk31_11 : allR (checkPair data31 12) 11 1 = true := by decide +kernel
theorem chunk31_12 : allR (checkPair data31 13) 0 8 = true := by decide +kernel
theorem chunk31_13 : allR (checkPair data31 13) 8 3 = true := by decide +kernel
theorem chunk31_14 : allR (checkPair data31 13) 11 2 = true := by decide +kernel
theorem chunk31_15 : allR (checkPair data31 14) 0 8 = true := by decide +kernel
theorem chunk31_16 : allR (checkPair data31 14) 8 3 = true := by decide +kernel
theorem chunk31_17 : allR (checkPair data31 14) 11 3 = true := by decide +kernel
theorem chunk31_18 : allR (checkPair data31 15) 0 8 = true := by decide +kernel
theorem chunk31_19 : allR (checkPair data31 15) 8 3 = true := by decide +kernel
theorem chunk31_20 : allR (checkPair data31 15) 11 3 = true := by decide +kernel
theorem chunk31_21 : allR (checkPair data31 15) 14 1 = true := by decide +kernel
theorem chunk31_22 : allR (checkPair data31 16) 0 8 = true := by decide +kernel
theorem chunk31_23 : allR (checkPair data31 16) 8 3 = true := by decide +kernel
theorem chunk31_24 : allR (checkPair data31 16) 11 3 = true := by decide +kernel
theorem chunk31_25 : allR (checkPair data31 16) 14 2 = true := by decide +kernel
theorem chunk31_26 : allR (checkPair data31 17) 0 8 = true := by decide +kernel
theorem chunk31_27 : allR (checkPair data31 17) 8 3 = true := by decide +kernel
theorem chunk31_28 : allR (checkPair data31 17) 11 3 = true := by decide +kernel
theorem chunk31_29 : allR (checkPair data31 17) 14 2 = true := by decide +kernel
theorem chunk31_30 : allR (checkPair data31 17) 16 1 = true := by decide +kernel
theorem chunk31_31 : allR (checkPair data31 18) 0 8 = true := by decide +kernel
theorem chunk31_32 : allR (checkPair data31 18) 8 3 = true := by decide +kernel
theorem chunk31_33 : allR (checkPair data31 18) 11 3 = true := by decide +kernel
theorem chunk31_34 : allR (checkPair data31 18) 14 2 = true := by decide +kernel
theorem chunk31_35 : allR (checkPair data31 18) 16 2 = true := by decide +kernel
theorem chunk31_36 : allR (checkPair data31 19) 0 8 = true := by decide +kernel
theorem chunk31_37 : allR (checkPair data31 19) 8 3 = true := by decide +kernel
theorem chunk31_38 : allR (checkPair data31 19) 11 3 = true := by decide +kernel
theorem chunk31_39 : allR (checkPair data31 19) 14 2 = true := by decide +kernel
theorem chunk31_40 : allR (checkPair data31 19) 16 2 = true := by decide +kernel
theorem chunk31_41 : allR (checkPair data31 19) 18 1 = true := by decide +kernel
theorem chunk31_42 : allR (checkPair data31 20) 0 8 = true := by decide +kernel
theorem chunk31_43 : allR (checkPair data31 20) 8 3 = true := by decide +kernel
theorem chunk31_44 : allR (checkPair data31 20) 11 3 = true := by decide +kernel
theorem chunk31_45 : allR (checkPair data31 20) 14 2 = true := by decide +kernel
theorem chunk31_46 : allR (checkPair data31 20) 16 2 = true := by decide +kernel
theorem chunk31_47 : allR (checkPair data31 20) 18 2 = true := by decide +kernel
theorem chunk31_48 : allR (checkPair data31 21) 0 8 = true := by decide +kernel
theorem chunk31_49 : allR (checkPair data31 21) 8 3 = true := by decide +kernel
theorem chunk31_50 : allR (checkPair data31 21) 11 3 = true := by decide +kernel
theorem chunk31_51 : allR (checkPair data31 21) 14 2 = true := by decide +kernel
theorem chunk31_52 : allR (checkPair data31 21) 16 2 = true := by decide +kernel
theorem chunk31_53 : allR (checkPair data31 21) 18 2 = true := by decide +kernel
theorem chunk31_54 : allR (checkPair data31 21) 20 1 = true := by decide +kernel
theorem chunk31_55 : allR (checkPair data31 22) 0 8 = true := by decide +kernel
theorem chunk31_56 : allR (checkPair data31 22) 8 3 = true := by decide +kernel
theorem chunk31_57 : allR (checkPair data31 22) 11 3 = true := by decide +kernel
theorem chunk31_58 : allR (checkPair data31 22) 14 2 = true := by decide +kernel
theorem chunk31_59 : allR (checkPair data31 22) 16 2 = true := by decide +kernel
theorem chunk31_60 : allR (checkPair data31 22) 18 2 = true := by decide +kernel
theorem chunk31_61 : allR (checkPair data31 22) 20 2 = true := by decide +kernel
theorem chunk31_62 : allR (checkPair data31 23) 0 8 = true := by decide +kernel
theorem chunk31_63 : allR (checkPair data31 23) 8 3 = true := by decide +kernel
theorem chunk31_64 : allR (checkPair data31 23) 11 3 = true := by decide +kernel
theorem chunk31_65 : allR (checkPair data31 23) 14 2 = true := by decide +kernel
theorem chunk31_66 : allR (checkPair data31 23) 16 2 = true := by decide +kernel
theorem chunk31_67 : allR (checkPair data31 23) 18 2 = true := by decide +kernel
theorem chunk31_68 : allR (checkPair data31 23) 20 2 = true := by decide +kernel
theorem chunk31_69 : allR (checkPair data31 23) 22 1 = true := by decide +kernel
theorem chunk31_70 : allR (checkPair data31 24) 0 8 = true := by decide +kernel
theorem chunk31_71 : allR (checkPair data31 24) 8 3 = true := by decide +kernel
theorem chunk31_72 : allR (checkPair data31 24) 11 3 = true := by decide +kernel
theorem chunk31_73 : allR (checkPair data31 24) 14 2 = true := by decide +kernel
theorem chunk31_74 : allR (checkPair data31 24) 16 2 = true := by decide +kernel
theorem chunk31_75 : allR (checkPair data31 24) 18 2 = true := by decide +kernel
theorem chunk31_76 : allR (checkPair data31 24) 20 2 = true := by decide +kernel
theorem chunk31_77 : allR (checkPair data31 24) 22 2 = true := by decide +kernel
theorem chunk31_78 : allR (checkPair data31 25) 0 8 = true := by decide +kernel
theorem chunk31_79 : allR (checkPair data31 25) 8 3 = true := by decide +kernel
theorem chunk31_80 : allR (checkPair data31 25) 11 3 = true := by decide +kernel
theorem chunk31_81 : allR (checkPair data31 25) 14 2 = true := by decide +kernel
theorem chunk31_82 : allR (checkPair data31 25) 16 2 = true := by decide +kernel
theorem chunk31_83 : allR (checkPair data31 25) 18 2 = true := by decide +kernel
theorem chunk31_84 : allR (checkPair data31 25) 20 2 = true := by decide +kernel
theorem chunk31_85 : allR (checkPair data31 25) 22 2 = true := by decide +kernel
theorem chunk31_86 : allR (checkPair data31 25) 24 1 = true := by decide +kernel
theorem chunk31_87 : allR (checkPair data31 26) 0 8 = true := by decide +kernel
theorem chunk31_88 : allR (checkPair data31 26) 8 3 = true := by decide +kernel
theorem chunk31_89 : allR (checkPair data31 26) 11 3 = true := by decide +kernel
theorem chunk31_90 : allR (checkPair data31 26) 14 2 = true := by decide +kernel
theorem chunk31_91 : allR (checkPair data31 26) 16 2 = true := by decide +kernel
theorem chunk31_92 : allR (checkPair data31 26) 18 2 = true := by decide +kernel
theorem chunk31_93 : allR (checkPair data31 26) 20 2 = true := by decide +kernel
theorem chunk31_94 : allR (checkPair data31 26) 22 2 = true := by decide +kernel
theorem chunk31_95 : allR (checkPair data31 26) 24 2 = true := by decide +kernel
theorem chunk31_96 : allR (checkPair data31 27) 0 8 = true := by decide +kernel
theorem chunk31_97 : allR (checkPair data31 27) 8 3 = true := by decide +kernel
theorem chunk31_98 : allR (checkPair data31 27) 11 3 = true := by decide +kernel
theorem chunk31_99 : allR (checkPair data31 27) 14 2 = true := by decide +kernel
theorem chunk31_100 : allR (checkPair data31 27) 16 2 = true := by decide +kernel
theorem chunk31_101 : allR (checkPair data31 27) 18 2 = true := by decide +kernel
theorem chunk31_102 : allR (checkPair data31 27) 20 2 = true := by decide +kernel
theorem chunk31_103 : allR (checkPair data31 27) 22 2 = true := by decide +kernel
theorem chunk31_104 : allR (checkPair data31 27) 24 2 = true := by decide +kernel
theorem chunk31_105 : allR (checkPair data31 27) 26 1 = true := by decide +kernel
theorem chunk31_106 : allR (checkPair data31 28) 0 8 = true := by decide +kernel
theorem chunk31_107 : allR (checkPair data31 28) 8 3 = true := by decide +kernel
theorem chunk31_108 : allR (checkPair data31 28) 11 3 = true := by decide +kernel
theorem chunk31_109 : allR (checkPair data31 28) 14 2 = true := by decide +kernel
theorem chunk31_110 : allR (checkPair data31 28) 16 2 = true := by decide +kernel
theorem chunk31_111 : allR (checkPair data31 28) 18 2 = true := by decide +kernel
theorem chunk31_112 : allR (checkPair data31 28) 20 2 = true := by decide +kernel
theorem chunk31_113 : allR (checkPair data31 28) 22 2 = true := by decide +kernel
theorem chunk31_114 : allR (checkPair data31 28) 24 2 = true := by decide +kernel
theorem chunk31_115 : allR (checkPair data31 28) 26 1 = true := by decide +kernel
theorem chunk31_116 : allR (checkPair data31 28) 27 1 = true := by decide +kernel
theorem chunk31_117 : allR (checkPair data31 29) 0 8 = true := by decide +kernel
theorem chunk31_118 : allR (checkPair data31 29) 8 3 = true := by decide +kernel
theorem chunk31_119 : allR (checkPair data31 29) 11 3 = true := by decide +kernel
theorem chunk31_120 : allR (checkPair data31 29) 14 2 = true := by decide +kernel
theorem chunk31_121 : allR (checkPair data31 29) 16 2 = true := by decide +kernel
theorem chunk31_122 : allR (checkPair data31 29) 18 2 = true := by decide +kernel
theorem chunk31_123 : allR (checkPair data31 29) 20 2 = true := by decide +kernel
theorem chunk31_124 : allR (checkPair data31 29) 22 2 = true := by decide +kernel
theorem chunk31_125 : allR (checkPair data31 29) 24 2 = true := by decide +kernel
theorem chunk31_126 : allR (checkPair data31 29) 26 1 = true := by decide +kernel
theorem chunk31_127 : allR (checkPair data31 29) 27 1 = true := by decide +kernel
theorem chunk31_128 : allR (checkPair data31 29) 28 1 = true := by decide +kernel
theorem chunk31_129 : allR (checkPair data31 30) 0 8 = true := by decide +kernel
theorem chunk31_130 : allR (checkPair data31 30) 8 3 = true := by decide +kernel
theorem chunk31_131 : allR (checkPair data31 30) 11 3 = true := by decide +kernel
theorem chunk31_132 : allR (checkPair data31 30) 14 2 = true := by decide +kernel
theorem chunk31_133 : allR (checkPair data31 30) 16 2 = true := by decide +kernel
theorem chunk31_134 : allR (checkPair data31 30) 18 2 = true := by decide +kernel
theorem chunk31_135 : allR (checkPair data31 30) 20 2 = true := by decide +kernel
theorem chunk31_136 : allR (checkPair data31 30) 22 2 = true := by decide +kernel
theorem chunk31_137 : allR (checkPair data31 30) 24 2 = true := by decide +kernel
theorem chunk31_138 : allR (checkPair data31 30) 26 1 = true := by decide +kernel
theorem chunk31_139 : allR (checkPair data31 30) 27 1 = true := by decide +kernel
theorem chunk31_140 : allR (checkPair data31 30) 28 1 = true := by decide +kernel
theorem chunk31_141 : allR (checkPair data31 30) 29 1 = true := by decide +kernel

theorem all31 : checkRange data31 0 31 = true := (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_zero data31) chunk31_0) chunk31_1) (checkRange_one (D := data31) (s3 := 8) chunk31_2)) (checkRange_one (D := data31) (s3 := 9) (allR_append chunk31_3 chunk31_4))) (checkRange_one (D := data31) (s3 := 10) (allR_append chunk31_5 chunk31_6))) (checkRange_one (D := data31) (s3 := 11) (allR_append chunk31_7 chunk31_8))) (checkRange_one (D := data31) (s3 := 12) (allR_append (allR_append chunk31_9 chunk31_10) chunk31_11))) (checkRange_one (D := data31) (s3 := 13) (allR_append (allR_append chunk31_12 chunk31_13) chunk31_14))) (checkRange_one (D := data31) (s3 := 14) (allR_append (allR_append chunk31_15 chunk31_16) chunk31_17))) (checkRange_one (D := data31) (s3 := 15) (allR_append (allR_append (allR_append chunk31_18 chunk31_19) chunk31_20) chunk31_21))) (checkRange_one (D := data31) (s3 := 16) (allR_append (allR_append (allR_append chunk31_22 chunk31_23) chunk31_24) chunk31_25))) (checkRange_one (D := data31) (s3 := 17) (allR_append (allR_append (allR_append (allR_append chunk31_26 chunk31_27) chunk31_28) chunk31_29) chunk31_30))) (checkRange_one (D := data31) (s3 := 18) (allR_append (allR_append (allR_append (allR_append chunk31_31 chunk31_32) chunk31_33) chunk31_34) chunk31_35))) (checkRange_one (D := data31) (s3 := 19) (allR_append (allR_append (allR_append (allR_append (allR_append chunk31_36 chunk31_37) chunk31_38) chunk31_39) chunk31_40) chunk31_41))) (checkRange_one (D := data31) (s3 := 20) (allR_append (allR_append (allR_append (allR_append (allR_append chunk31_42 chunk31_43) chunk31_44) chunk31_45) chunk31_46) chunk31_47))) (checkRange_one (D := data31) (s3 := 21) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk31_48 chunk31_49) chunk31_50) chunk31_51) chunk31_52) chunk31_53) chunk31_54))) (checkRange_one (D := data31) (s3 := 22) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk31_55 chunk31_56) chunk31_57) chunk31_58) chunk31_59) chunk31_60) chunk31_61))) (checkRange_one (D := data31) (s3 := 23) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk31_62 chunk31_63) chunk31_64) chunk31_65) chunk31_66) chunk31_67) chunk31_68) chunk31_69))) (checkRange_one (D := data31) (s3 := 24) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk31_70 chunk31_71) chunk31_72) chunk31_73) chunk31_74) chunk31_75) chunk31_76) chunk31_77))) (checkRange_one (D := data31) (s3 := 25) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk31_78 chunk31_79) chunk31_80) chunk31_81) chunk31_82) chunk31_83) chunk31_84) chunk31_85) chunk31_86))) (checkRange_one (D := data31) (s3 := 26) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk31_87 chunk31_88) chunk31_89) chunk31_90) chunk31_91) chunk31_92) chunk31_93) chunk31_94) chunk31_95))) (checkRange_one (D := data31) (s3 := 27) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk31_96 chunk31_97) chunk31_98) chunk31_99) chunk31_100) chunk31_101) chunk31_102) chunk31_103) chunk31_104) chunk31_105))) (checkRange_one (D := data31) (s3 := 28) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk31_106 chunk31_107) chunk31_108) chunk31_109) chunk31_110) chunk31_111) chunk31_112) chunk31_113) chunk31_114) chunk31_115) chunk31_116))) (checkRange_one (D := data31) (s3 := 29) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk31_117 chunk31_118) chunk31_119) chunk31_120) chunk31_121) chunk31_122) chunk31_123) chunk31_124) chunk31_125) chunk31_126) chunk31_127) chunk31_128))) (checkRange_one (D := data31) (s3 := 30) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk31_129 chunk31_130) chunk31_131) chunk31_132) chunk31_133) chunk31_134) chunk31_135) chunk31_136) chunk31_137) chunk31_138) chunk31_139) chunk31_140) chunk31_141)))

/-- `Q_31` has a 1-factorization in which every union of 3 distinct factors is connected (kernel-checked). -/
theorem goodR31 : GoodR 31 3 := goodR_of_checkRange global31 all31

end HypercubeFactorization
