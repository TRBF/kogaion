import OpenProblems.HypercubeFactorization.Data32
import OpenProblems.HypercubeFactorization.Construction

/-! Kernel-checked (`decide +kernel`, no `native_decide`) certificate for `d = 32`. -/

namespace HypercubeFactorization

set_option maxRecDepth 1000000
set_option maxHeartbeats 0

theorem global32 : checkGlobal data32 = true := by decide +kernel

theorem chunk32_0 : checkRange data32 0 7 = true := by decide +kernel
theorem chunk32_1 : checkRange data32 7 1 = true := by decide +kernel
theorem chunk32_2 : allR (checkPair data32 8) 0 8 = true := by decide +kernel
theorem chunk32_3 : allR (checkPair data32 9) 0 8 = true := by decide +kernel
theorem chunk32_4 : allR (checkPair data32 9) 8 1 = true := by decide +kernel
theorem chunk32_5 : allR (checkPair data32 10) 0 8 = true := by decide +kernel
theorem chunk32_6 : allR (checkPair data32 10) 8 2 = true := by decide +kernel
theorem chunk32_7 : allR (checkPair data32 11) 0 8 = true := by decide +kernel
theorem chunk32_8 : allR (checkPair data32 11) 8 3 = true := by decide +kernel
theorem chunk32_9 : allR (checkPair data32 12) 0 8 = true := by decide +kernel
theorem chunk32_10 : allR (checkPair data32 12) 8 3 = true := by decide +kernel
theorem chunk32_11 : allR (checkPair data32 12) 11 1 = true := by decide +kernel
theorem chunk32_12 : allR (checkPair data32 13) 0 8 = true := by decide +kernel
theorem chunk32_13 : allR (checkPair data32 13) 8 3 = true := by decide +kernel
theorem chunk32_14 : allR (checkPair data32 13) 11 2 = true := by decide +kernel
theorem chunk32_15 : allR (checkPair data32 14) 0 8 = true := by decide +kernel
theorem chunk32_16 : allR (checkPair data32 14) 8 3 = true := by decide +kernel
theorem chunk32_17 : allR (checkPair data32 14) 11 3 = true := by decide +kernel
theorem chunk32_18 : allR (checkPair data32 15) 0 8 = true := by decide +kernel
theorem chunk32_19 : allR (checkPair data32 15) 8 3 = true := by decide +kernel
theorem chunk32_20 : allR (checkPair data32 15) 11 3 = true := by decide +kernel
theorem chunk32_21 : allR (checkPair data32 15) 14 1 = true := by decide +kernel
theorem chunk32_22 : allR (checkPair data32 16) 0 8 = true := by decide +kernel
theorem chunk32_23 : allR (checkPair data32 16) 8 3 = true := by decide +kernel
theorem chunk32_24 : allR (checkPair data32 16) 11 3 = true := by decide +kernel
theorem chunk32_25 : allR (checkPair data32 16) 14 2 = true := by decide +kernel
theorem chunk32_26 : allR (checkPair data32 17) 0 8 = true := by decide +kernel
theorem chunk32_27 : allR (checkPair data32 17) 8 3 = true := by decide +kernel
theorem chunk32_28 : allR (checkPair data32 17) 11 3 = true := by decide +kernel
theorem chunk32_29 : allR (checkPair data32 17) 14 2 = true := by decide +kernel
theorem chunk32_30 : allR (checkPair data32 17) 16 1 = true := by decide +kernel
theorem chunk32_31 : allR (checkPair data32 18) 0 8 = true := by decide +kernel
theorem chunk32_32 : allR (checkPair data32 18) 8 3 = true := by decide +kernel
theorem chunk32_33 : allR (checkPair data32 18) 11 3 = true := by decide +kernel
theorem chunk32_34 : allR (checkPair data32 18) 14 2 = true := by decide +kernel
theorem chunk32_35 : allR (checkPair data32 18) 16 2 = true := by decide +kernel
theorem chunk32_36 : allR (checkPair data32 19) 0 8 = true := by decide +kernel
theorem chunk32_37 : allR (checkPair data32 19) 8 3 = true := by decide +kernel
theorem chunk32_38 : allR (checkPair data32 19) 11 3 = true := by decide +kernel
theorem chunk32_39 : allR (checkPair data32 19) 14 2 = true := by decide +kernel
theorem chunk32_40 : allR (checkPair data32 19) 16 2 = true := by decide +kernel
theorem chunk32_41 : allR (checkPair data32 19) 18 1 = true := by decide +kernel
theorem chunk32_42 : allR (checkPair data32 20) 0 8 = true := by decide +kernel
theorem chunk32_43 : allR (checkPair data32 20) 8 3 = true := by decide +kernel
theorem chunk32_44 : allR (checkPair data32 20) 11 3 = true := by decide +kernel
theorem chunk32_45 : allR (checkPair data32 20) 14 2 = true := by decide +kernel
theorem chunk32_46 : allR (checkPair data32 20) 16 2 = true := by decide +kernel
theorem chunk32_47 : allR (checkPair data32 20) 18 2 = true := by decide +kernel
theorem chunk32_48 : allR (checkPair data32 21) 0 8 = true := by decide +kernel
theorem chunk32_49 : allR (checkPair data32 21) 8 3 = true := by decide +kernel
theorem chunk32_50 : allR (checkPair data32 21) 11 3 = true := by decide +kernel
theorem chunk32_51 : allR (checkPair data32 21) 14 2 = true := by decide +kernel
theorem chunk32_52 : allR (checkPair data32 21) 16 2 = true := by decide +kernel
theorem chunk32_53 : allR (checkPair data32 21) 18 2 = true := by decide +kernel
theorem chunk32_54 : allR (checkPair data32 21) 20 1 = true := by decide +kernel
theorem chunk32_55 : allR (checkPair data32 22) 0 8 = true := by decide +kernel
theorem chunk32_56 : allR (checkPair data32 22) 8 3 = true := by decide +kernel
theorem chunk32_57 : allR (checkPair data32 22) 11 3 = true := by decide +kernel
theorem chunk32_58 : allR (checkPair data32 22) 14 2 = true := by decide +kernel
theorem chunk32_59 : allR (checkPair data32 22) 16 2 = true := by decide +kernel
theorem chunk32_60 : allR (checkPair data32 22) 18 2 = true := by decide +kernel
theorem chunk32_61 : allR (checkPair data32 22) 20 2 = true := by decide +kernel
theorem chunk32_62 : allR (checkPair data32 23) 0 8 = true := by decide +kernel
theorem chunk32_63 : allR (checkPair data32 23) 8 3 = true := by decide +kernel
theorem chunk32_64 : allR (checkPair data32 23) 11 3 = true := by decide +kernel
theorem chunk32_65 : allR (checkPair data32 23) 14 2 = true := by decide +kernel
theorem chunk32_66 : allR (checkPair data32 23) 16 2 = true := by decide +kernel
theorem chunk32_67 : allR (checkPair data32 23) 18 2 = true := by decide +kernel
theorem chunk32_68 : allR (checkPair data32 23) 20 2 = true := by decide +kernel
theorem chunk32_69 : allR (checkPair data32 23) 22 1 = true := by decide +kernel
theorem chunk32_70 : allR (checkPair data32 24) 0 8 = true := by decide +kernel
theorem chunk32_71 : allR (checkPair data32 24) 8 3 = true := by decide +kernel
theorem chunk32_72 : allR (checkPair data32 24) 11 3 = true := by decide +kernel
theorem chunk32_73 : allR (checkPair data32 24) 14 2 = true := by decide +kernel
theorem chunk32_74 : allR (checkPair data32 24) 16 2 = true := by decide +kernel
theorem chunk32_75 : allR (checkPair data32 24) 18 2 = true := by decide +kernel
theorem chunk32_76 : allR (checkPair data32 24) 20 2 = true := by decide +kernel
theorem chunk32_77 : allR (checkPair data32 24) 22 2 = true := by decide +kernel
theorem chunk32_78 : allR (checkPair data32 25) 0 8 = true := by decide +kernel
theorem chunk32_79 : allR (checkPair data32 25) 8 3 = true := by decide +kernel
theorem chunk32_80 : allR (checkPair data32 25) 11 3 = true := by decide +kernel
theorem chunk32_81 : allR (checkPair data32 25) 14 2 = true := by decide +kernel
theorem chunk32_82 : allR (checkPair data32 25) 16 2 = true := by decide +kernel
theorem chunk32_83 : allR (checkPair data32 25) 18 2 = true := by decide +kernel
theorem chunk32_84 : allR (checkPair data32 25) 20 2 = true := by decide +kernel
theorem chunk32_85 : allR (checkPair data32 25) 22 2 = true := by decide +kernel
theorem chunk32_86 : allR (checkPair data32 25) 24 1 = true := by decide +kernel
theorem chunk32_87 : allR (checkPair data32 26) 0 8 = true := by decide +kernel
theorem chunk32_88 : allR (checkPair data32 26) 8 3 = true := by decide +kernel
theorem chunk32_89 : allR (checkPair data32 26) 11 3 = true := by decide +kernel
theorem chunk32_90 : allR (checkPair data32 26) 14 2 = true := by decide +kernel
theorem chunk32_91 : allR (checkPair data32 26) 16 2 = true := by decide +kernel
theorem chunk32_92 : allR (checkPair data32 26) 18 2 = true := by decide +kernel
theorem chunk32_93 : allR (checkPair data32 26) 20 2 = true := by decide +kernel
theorem chunk32_94 : allR (checkPair data32 26) 22 2 = true := by decide +kernel
theorem chunk32_95 : allR (checkPair data32 26) 24 2 = true := by decide +kernel
theorem chunk32_96 : allR (checkPair data32 27) 0 8 = true := by decide +kernel
theorem chunk32_97 : allR (checkPair data32 27) 8 3 = true := by decide +kernel
theorem chunk32_98 : allR (checkPair data32 27) 11 3 = true := by decide +kernel
theorem chunk32_99 : allR (checkPair data32 27) 14 2 = true := by decide +kernel
theorem chunk32_100 : allR (checkPair data32 27) 16 2 = true := by decide +kernel
theorem chunk32_101 : allR (checkPair data32 27) 18 2 = true := by decide +kernel
theorem chunk32_102 : allR (checkPair data32 27) 20 2 = true := by decide +kernel
theorem chunk32_103 : allR (checkPair data32 27) 22 2 = true := by decide +kernel
theorem chunk32_104 : allR (checkPair data32 27) 24 2 = true := by decide +kernel
theorem chunk32_105 : allR (checkPair data32 27) 26 1 = true := by decide +kernel
theorem chunk32_106 : allR (checkPair data32 28) 0 8 = true := by decide +kernel
theorem chunk32_107 : allR (checkPair data32 28) 8 3 = true := by decide +kernel
theorem chunk32_108 : allR (checkPair data32 28) 11 3 = true := by decide +kernel
theorem chunk32_109 : allR (checkPair data32 28) 14 2 = true := by decide +kernel
theorem chunk32_110 : allR (checkPair data32 28) 16 2 = true := by decide +kernel
theorem chunk32_111 : allR (checkPair data32 28) 18 2 = true := by decide +kernel
theorem chunk32_112 : allR (checkPair data32 28) 20 2 = true := by decide +kernel
theorem chunk32_113 : allR (checkPair data32 28) 22 2 = true := by decide +kernel
theorem chunk32_114 : allR (checkPair data32 28) 24 2 = true := by decide +kernel
theorem chunk32_115 : allR (checkPair data32 28) 26 1 = true := by decide +kernel
theorem chunk32_116 : allR (checkPair data32 28) 27 1 = true := by decide +kernel
theorem chunk32_117 : allR (checkPair data32 29) 0 8 = true := by decide +kernel
theorem chunk32_118 : allR (checkPair data32 29) 8 3 = true := by decide +kernel
theorem chunk32_119 : allR (checkPair data32 29) 11 3 = true := by decide +kernel
theorem chunk32_120 : allR (checkPair data32 29) 14 2 = true := by decide +kernel
theorem chunk32_121 : allR (checkPair data32 29) 16 2 = true := by decide +kernel
theorem chunk32_122 : allR (checkPair data32 29) 18 2 = true := by decide +kernel
theorem chunk32_123 : allR (checkPair data32 29) 20 2 = true := by decide +kernel
theorem chunk32_124 : allR (checkPair data32 29) 22 2 = true := by decide +kernel
theorem chunk32_125 : allR (checkPair data32 29) 24 2 = true := by decide +kernel
theorem chunk32_126 : allR (checkPair data32 29) 26 1 = true := by decide +kernel
theorem chunk32_127 : allR (checkPair data32 29) 27 1 = true := by decide +kernel
theorem chunk32_128 : allR (checkPair data32 29) 28 1 = true := by decide +kernel
theorem chunk32_129 : allR (checkPair data32 30) 0 8 = true := by decide +kernel
theorem chunk32_130 : allR (checkPair data32 30) 8 3 = true := by decide +kernel
theorem chunk32_131 : allR (checkPair data32 30) 11 3 = true := by decide +kernel
theorem chunk32_132 : allR (checkPair data32 30) 14 2 = true := by decide +kernel
theorem chunk32_133 : allR (checkPair data32 30) 16 2 = true := by decide +kernel
theorem chunk32_134 : allR (checkPair data32 30) 18 2 = true := by decide +kernel
theorem chunk32_135 : allR (checkPair data32 30) 20 2 = true := by decide +kernel
theorem chunk32_136 : allR (checkPair data32 30) 22 2 = true := by decide +kernel
theorem chunk32_137 : allR (checkPair data32 30) 24 2 = true := by decide +kernel
theorem chunk32_138 : allR (checkPair data32 30) 26 1 = true := by decide +kernel
theorem chunk32_139 : allR (checkPair data32 30) 27 1 = true := by decide +kernel
theorem chunk32_140 : allR (checkPair data32 30) 28 1 = true := by decide +kernel
theorem chunk32_141 : allR (checkPair data32 30) 29 1 = true := by decide +kernel
theorem chunk32_142 : allR (checkPair data32 31) 0 8 = true := by decide +kernel
theorem chunk32_143 : allR (checkPair data32 31) 8 3 = true := by decide +kernel
theorem chunk32_144 : allR (checkPair data32 31) 11 3 = true := by decide +kernel
theorem chunk32_145 : allR (checkPair data32 31) 14 2 = true := by decide +kernel
theorem chunk32_146 : allR (checkPair data32 31) 16 2 = true := by decide +kernel
theorem chunk32_147 : allR (checkPair data32 31) 18 2 = true := by decide +kernel
theorem chunk32_148 : allR (checkPair data32 31) 20 2 = true := by decide +kernel
theorem chunk32_149 : allR (checkPair data32 31) 22 2 = true := by decide +kernel
theorem chunk32_150 : allR (checkPair data32 31) 24 2 = true := by decide +kernel
theorem chunk32_151 : allR (checkPair data32 31) 26 1 = true := by decide +kernel
theorem chunk32_152 : allR (checkPair data32 31) 27 1 = true := by decide +kernel
theorem chunk32_153 : allR (checkPair data32 31) 28 1 = true := by decide +kernel
theorem chunk32_154 : allR (checkPair data32 31) 29 1 = true := by decide +kernel
theorem chunk32_155 : allR (checkPair data32 31) 30 1 = true := by decide +kernel

theorem all32 : checkRange data32 0 32 = true := (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_zero data32) chunk32_0) chunk32_1) (checkRange_one (D := data32) (s3 := 8) chunk32_2)) (checkRange_one (D := data32) (s3 := 9) (allR_append chunk32_3 chunk32_4))) (checkRange_one (D := data32) (s3 := 10) (allR_append chunk32_5 chunk32_6))) (checkRange_one (D := data32) (s3 := 11) (allR_append chunk32_7 chunk32_8))) (checkRange_one (D := data32) (s3 := 12) (allR_append (allR_append chunk32_9 chunk32_10) chunk32_11))) (checkRange_one (D := data32) (s3 := 13) (allR_append (allR_append chunk32_12 chunk32_13) chunk32_14))) (checkRange_one (D := data32) (s3 := 14) (allR_append (allR_append chunk32_15 chunk32_16) chunk32_17))) (checkRange_one (D := data32) (s3 := 15) (allR_append (allR_append (allR_append chunk32_18 chunk32_19) chunk32_20) chunk32_21))) (checkRange_one (D := data32) (s3 := 16) (allR_append (allR_append (allR_append chunk32_22 chunk32_23) chunk32_24) chunk32_25))) (checkRange_one (D := data32) (s3 := 17) (allR_append (allR_append (allR_append (allR_append chunk32_26 chunk32_27) chunk32_28) chunk32_29) chunk32_30))) (checkRange_one (D := data32) (s3 := 18) (allR_append (allR_append (allR_append (allR_append chunk32_31 chunk32_32) chunk32_33) chunk32_34) chunk32_35))) (checkRange_one (D := data32) (s3 := 19) (allR_append (allR_append (allR_append (allR_append (allR_append chunk32_36 chunk32_37) chunk32_38) chunk32_39) chunk32_40) chunk32_41))) (checkRange_one (D := data32) (s3 := 20) (allR_append (allR_append (allR_append (allR_append (allR_append chunk32_42 chunk32_43) chunk32_44) chunk32_45) chunk32_46) chunk32_47))) (checkRange_one (D := data32) (s3 := 21) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk32_48 chunk32_49) chunk32_50) chunk32_51) chunk32_52) chunk32_53) chunk32_54))) (checkRange_one (D := data32) (s3 := 22) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk32_55 chunk32_56) chunk32_57) chunk32_58) chunk32_59) chunk32_60) chunk32_61))) (checkRange_one (D := data32) (s3 := 23) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk32_62 chunk32_63) chunk32_64) chunk32_65) chunk32_66) chunk32_67) chunk32_68) chunk32_69))) (checkRange_one (D := data32) (s3 := 24) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk32_70 chunk32_71) chunk32_72) chunk32_73) chunk32_74) chunk32_75) chunk32_76) chunk32_77))) (checkRange_one (D := data32) (s3 := 25) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk32_78 chunk32_79) chunk32_80) chunk32_81) chunk32_82) chunk32_83) chunk32_84) chunk32_85) chunk32_86))) (checkRange_one (D := data32) (s3 := 26) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk32_87 chunk32_88) chunk32_89) chunk32_90) chunk32_91) chunk32_92) chunk32_93) chunk32_94) chunk32_95))) (checkRange_one (D := data32) (s3 := 27) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk32_96 chunk32_97) chunk32_98) chunk32_99) chunk32_100) chunk32_101) chunk32_102) chunk32_103) chunk32_104) chunk32_105))) (checkRange_one (D := data32) (s3 := 28) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk32_106 chunk32_107) chunk32_108) chunk32_109) chunk32_110) chunk32_111) chunk32_112) chunk32_113) chunk32_114) chunk32_115) chunk32_116))) (checkRange_one (D := data32) (s3 := 29) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk32_117 chunk32_118) chunk32_119) chunk32_120) chunk32_121) chunk32_122) chunk32_123) chunk32_124) chunk32_125) chunk32_126) chunk32_127) chunk32_128))) (checkRange_one (D := data32) (s3 := 30) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk32_129 chunk32_130) chunk32_131) chunk32_132) chunk32_133) chunk32_134) chunk32_135) chunk32_136) chunk32_137) chunk32_138) chunk32_139) chunk32_140) chunk32_141))) (checkRange_one (D := data32) (s3 := 31) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk32_142 chunk32_143) chunk32_144) chunk32_145) chunk32_146) chunk32_147) chunk32_148) chunk32_149) chunk32_150) chunk32_151) chunk32_152) chunk32_153) chunk32_154) chunk32_155)))

/-- `Q_32` has a 1-factorization in which every union of 3 distinct factors is connected (kernel-checked). -/
theorem goodR32 : GoodR 32 3 := goodR_of_checkRange global32 all32

end HypercubeFactorization
