import OpenProblems.HypercubeFactorization.Data28
import OpenProblems.HypercubeFactorization.Construction

/-! Kernel-checked (`decide +kernel`, no `native_decide`) certificate for `d = 28`. -/

namespace HypercubeFactorization

set_option maxRecDepth 1000000
set_option maxHeartbeats 0

theorem global28 : checkGlobal data28 = true := by decide +kernel

theorem chunk28_0 : checkRange data28 0 7 = true := by decide +kernel
theorem chunk28_1 : checkRange data28 7 1 = true := by decide +kernel
theorem chunk28_2 : allR (checkPair data28 8) 0 8 = true := by decide +kernel
theorem chunk28_3 : allR (checkPair data28 9) 0 8 = true := by decide +kernel
theorem chunk28_4 : allR (checkPair data28 9) 8 1 = true := by decide +kernel
theorem chunk28_5 : allR (checkPair data28 10) 0 8 = true := by decide +kernel
theorem chunk28_6 : allR (checkPair data28 10) 8 2 = true := by decide +kernel
theorem chunk28_7 : allR (checkPair data28 11) 0 8 = true := by decide +kernel
theorem chunk28_8 : allR (checkPair data28 11) 8 3 = true := by decide +kernel
theorem chunk28_9 : allR (checkPair data28 12) 0 8 = true := by decide +kernel
theorem chunk28_10 : allR (checkPair data28 12) 8 3 = true := by decide +kernel
theorem chunk28_11 : allR (checkPair data28 12) 11 1 = true := by decide +kernel
theorem chunk28_12 : allR (checkPair data28 13) 0 8 = true := by decide +kernel
theorem chunk28_13 : allR (checkPair data28 13) 8 3 = true := by decide +kernel
theorem chunk28_14 : allR (checkPair data28 13) 11 2 = true := by decide +kernel
theorem chunk28_15 : allR (checkPair data28 14) 0 8 = true := by decide +kernel
theorem chunk28_16 : allR (checkPair data28 14) 8 3 = true := by decide +kernel
theorem chunk28_17 : allR (checkPair data28 14) 11 3 = true := by decide +kernel
theorem chunk28_18 : allR (checkPair data28 15) 0 8 = true := by decide +kernel
theorem chunk28_19 : allR (checkPair data28 15) 8 3 = true := by decide +kernel
theorem chunk28_20 : allR (checkPair data28 15) 11 3 = true := by decide +kernel
theorem chunk28_21 : allR (checkPair data28 15) 14 1 = true := by decide +kernel
theorem chunk28_22 : allR (checkPair data28 16) 0 8 = true := by decide +kernel
theorem chunk28_23 : allR (checkPair data28 16) 8 3 = true := by decide +kernel
theorem chunk28_24 : allR (checkPair data28 16) 11 3 = true := by decide +kernel
theorem chunk28_25 : allR (checkPair data28 16) 14 2 = true := by decide +kernel
theorem chunk28_26 : allR (checkPair data28 17) 0 8 = true := by decide +kernel
theorem chunk28_27 : allR (checkPair data28 17) 8 3 = true := by decide +kernel
theorem chunk28_28 : allR (checkPair data28 17) 11 3 = true := by decide +kernel
theorem chunk28_29 : allR (checkPair data28 17) 14 2 = true := by decide +kernel
theorem chunk28_30 : allR (checkPair data28 17) 16 1 = true := by decide +kernel
theorem chunk28_31 : allR (checkPair data28 18) 0 8 = true := by decide +kernel
theorem chunk28_32 : allR (checkPair data28 18) 8 3 = true := by decide +kernel
theorem chunk28_33 : allR (checkPair data28 18) 11 3 = true := by decide +kernel
theorem chunk28_34 : allR (checkPair data28 18) 14 2 = true := by decide +kernel
theorem chunk28_35 : allR (checkPair data28 18) 16 2 = true := by decide +kernel
theorem chunk28_36 : allR (checkPair data28 19) 0 8 = true := by decide +kernel
theorem chunk28_37 : allR (checkPair data28 19) 8 3 = true := by decide +kernel
theorem chunk28_38 : allR (checkPair data28 19) 11 3 = true := by decide +kernel
theorem chunk28_39 : allR (checkPair data28 19) 14 2 = true := by decide +kernel
theorem chunk28_40 : allR (checkPair data28 19) 16 2 = true := by decide +kernel
theorem chunk28_41 : allR (checkPair data28 19) 18 1 = true := by decide +kernel
theorem chunk28_42 : allR (checkPair data28 20) 0 8 = true := by decide +kernel
theorem chunk28_43 : allR (checkPair data28 20) 8 3 = true := by decide +kernel
theorem chunk28_44 : allR (checkPair data28 20) 11 3 = true := by decide +kernel
theorem chunk28_45 : allR (checkPair data28 20) 14 2 = true := by decide +kernel
theorem chunk28_46 : allR (checkPair data28 20) 16 2 = true := by decide +kernel
theorem chunk28_47 : allR (checkPair data28 20) 18 2 = true := by decide +kernel
theorem chunk28_48 : allR (checkPair data28 21) 0 8 = true := by decide +kernel
theorem chunk28_49 : allR (checkPair data28 21) 8 3 = true := by decide +kernel
theorem chunk28_50 : allR (checkPair data28 21) 11 3 = true := by decide +kernel
theorem chunk28_51 : allR (checkPair data28 21) 14 2 = true := by decide +kernel
theorem chunk28_52 : allR (checkPair data28 21) 16 2 = true := by decide +kernel
theorem chunk28_53 : allR (checkPair data28 21) 18 2 = true := by decide +kernel
theorem chunk28_54 : allR (checkPair data28 21) 20 1 = true := by decide +kernel
theorem chunk28_55 : allR (checkPair data28 22) 0 8 = true := by decide +kernel
theorem chunk28_56 : allR (checkPair data28 22) 8 3 = true := by decide +kernel
theorem chunk28_57 : allR (checkPair data28 22) 11 3 = true := by decide +kernel
theorem chunk28_58 : allR (checkPair data28 22) 14 2 = true := by decide +kernel
theorem chunk28_59 : allR (checkPair data28 22) 16 2 = true := by decide +kernel
theorem chunk28_60 : allR (checkPair data28 22) 18 2 = true := by decide +kernel
theorem chunk28_61 : allR (checkPair data28 22) 20 2 = true := by decide +kernel
theorem chunk28_62 : allR (checkPair data28 23) 0 8 = true := by decide +kernel
theorem chunk28_63 : allR (checkPair data28 23) 8 3 = true := by decide +kernel
theorem chunk28_64 : allR (checkPair data28 23) 11 3 = true := by decide +kernel
theorem chunk28_65 : allR (checkPair data28 23) 14 2 = true := by decide +kernel
theorem chunk28_66 : allR (checkPair data28 23) 16 2 = true := by decide +kernel
theorem chunk28_67 : allR (checkPair data28 23) 18 2 = true := by decide +kernel
theorem chunk28_68 : allR (checkPair data28 23) 20 2 = true := by decide +kernel
theorem chunk28_69 : allR (checkPair data28 23) 22 1 = true := by decide +kernel
theorem chunk28_70 : allR (checkPair data28 24) 0 8 = true := by decide +kernel
theorem chunk28_71 : allR (checkPair data28 24) 8 3 = true := by decide +kernel
theorem chunk28_72 : allR (checkPair data28 24) 11 3 = true := by decide +kernel
theorem chunk28_73 : allR (checkPair data28 24) 14 2 = true := by decide +kernel
theorem chunk28_74 : allR (checkPair data28 24) 16 2 = true := by decide +kernel
theorem chunk28_75 : allR (checkPair data28 24) 18 2 = true := by decide +kernel
theorem chunk28_76 : allR (checkPair data28 24) 20 2 = true := by decide +kernel
theorem chunk28_77 : allR (checkPair data28 24) 22 2 = true := by decide +kernel
theorem chunk28_78 : allR (checkPair data28 25) 0 8 = true := by decide +kernel
theorem chunk28_79 : allR (checkPair data28 25) 8 3 = true := by decide +kernel
theorem chunk28_80 : allR (checkPair data28 25) 11 3 = true := by decide +kernel
theorem chunk28_81 : allR (checkPair data28 25) 14 2 = true := by decide +kernel
theorem chunk28_82 : allR (checkPair data28 25) 16 2 = true := by decide +kernel
theorem chunk28_83 : allR (checkPair data28 25) 18 2 = true := by decide +kernel
theorem chunk28_84 : allR (checkPair data28 25) 20 2 = true := by decide +kernel
theorem chunk28_85 : allR (checkPair data28 25) 22 2 = true := by decide +kernel
theorem chunk28_86 : allR (checkPair data28 25) 24 1 = true := by decide +kernel
theorem chunk28_87 : allR (checkPair data28 26) 0 8 = true := by decide +kernel
theorem chunk28_88 : allR (checkPair data28 26) 8 3 = true := by decide +kernel
theorem chunk28_89 : allR (checkPair data28 26) 11 3 = true := by decide +kernel
theorem chunk28_90 : allR (checkPair data28 26) 14 2 = true := by decide +kernel
theorem chunk28_91 : allR (checkPair data28 26) 16 2 = true := by decide +kernel
theorem chunk28_92 : allR (checkPair data28 26) 18 2 = true := by decide +kernel
theorem chunk28_93 : allR (checkPair data28 26) 20 2 = true := by decide +kernel
theorem chunk28_94 : allR (checkPair data28 26) 22 2 = true := by decide +kernel
theorem chunk28_95 : allR (checkPair data28 26) 24 2 = true := by decide +kernel
theorem chunk28_96 : allR (checkPair data28 27) 0 8 = true := by decide +kernel
theorem chunk28_97 : allR (checkPair data28 27) 8 3 = true := by decide +kernel
theorem chunk28_98 : allR (checkPair data28 27) 11 3 = true := by decide +kernel
theorem chunk28_99 : allR (checkPair data28 27) 14 2 = true := by decide +kernel
theorem chunk28_100 : allR (checkPair data28 27) 16 2 = true := by decide +kernel
theorem chunk28_101 : allR (checkPair data28 27) 18 2 = true := by decide +kernel
theorem chunk28_102 : allR (checkPair data28 27) 20 2 = true := by decide +kernel
theorem chunk28_103 : allR (checkPair data28 27) 22 2 = true := by decide +kernel
theorem chunk28_104 : allR (checkPair data28 27) 24 2 = true := by decide +kernel
theorem chunk28_105 : allR (checkPair data28 27) 26 1 = true := by decide +kernel

theorem all28 : checkRange data28 0 28 = true := (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_zero data28) chunk28_0) chunk28_1) (checkRange_one (D := data28) (s3 := 8) chunk28_2)) (checkRange_one (D := data28) (s3 := 9) (allR_append chunk28_3 chunk28_4))) (checkRange_one (D := data28) (s3 := 10) (allR_append chunk28_5 chunk28_6))) (checkRange_one (D := data28) (s3 := 11) (allR_append chunk28_7 chunk28_8))) (checkRange_one (D := data28) (s3 := 12) (allR_append (allR_append chunk28_9 chunk28_10) chunk28_11))) (checkRange_one (D := data28) (s3 := 13) (allR_append (allR_append chunk28_12 chunk28_13) chunk28_14))) (checkRange_one (D := data28) (s3 := 14) (allR_append (allR_append chunk28_15 chunk28_16) chunk28_17))) (checkRange_one (D := data28) (s3 := 15) (allR_append (allR_append (allR_append chunk28_18 chunk28_19) chunk28_20) chunk28_21))) (checkRange_one (D := data28) (s3 := 16) (allR_append (allR_append (allR_append chunk28_22 chunk28_23) chunk28_24) chunk28_25))) (checkRange_one (D := data28) (s3 := 17) (allR_append (allR_append (allR_append (allR_append chunk28_26 chunk28_27) chunk28_28) chunk28_29) chunk28_30))) (checkRange_one (D := data28) (s3 := 18) (allR_append (allR_append (allR_append (allR_append chunk28_31 chunk28_32) chunk28_33) chunk28_34) chunk28_35))) (checkRange_one (D := data28) (s3 := 19) (allR_append (allR_append (allR_append (allR_append (allR_append chunk28_36 chunk28_37) chunk28_38) chunk28_39) chunk28_40) chunk28_41))) (checkRange_one (D := data28) (s3 := 20) (allR_append (allR_append (allR_append (allR_append (allR_append chunk28_42 chunk28_43) chunk28_44) chunk28_45) chunk28_46) chunk28_47))) (checkRange_one (D := data28) (s3 := 21) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk28_48 chunk28_49) chunk28_50) chunk28_51) chunk28_52) chunk28_53) chunk28_54))) (checkRange_one (D := data28) (s3 := 22) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk28_55 chunk28_56) chunk28_57) chunk28_58) chunk28_59) chunk28_60) chunk28_61))) (checkRange_one (D := data28) (s3 := 23) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk28_62 chunk28_63) chunk28_64) chunk28_65) chunk28_66) chunk28_67) chunk28_68) chunk28_69))) (checkRange_one (D := data28) (s3 := 24) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk28_70 chunk28_71) chunk28_72) chunk28_73) chunk28_74) chunk28_75) chunk28_76) chunk28_77))) (checkRange_one (D := data28) (s3 := 25) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk28_78 chunk28_79) chunk28_80) chunk28_81) chunk28_82) chunk28_83) chunk28_84) chunk28_85) chunk28_86))) (checkRange_one (D := data28) (s3 := 26) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk28_87 chunk28_88) chunk28_89) chunk28_90) chunk28_91) chunk28_92) chunk28_93) chunk28_94) chunk28_95))) (checkRange_one (D := data28) (s3 := 27) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk28_96 chunk28_97) chunk28_98) chunk28_99) chunk28_100) chunk28_101) chunk28_102) chunk28_103) chunk28_104) chunk28_105)))

/-- `Q_28` has a 1-factorization in which every union of 3 distinct factors is connected (kernel-checked). -/
theorem goodR28 : GoodR 28 3 := goodR_of_checkRange global28 all28

end HypercubeFactorization
