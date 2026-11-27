import OpenProblems.HypercubeFactorization.Data27
import OpenProblems.HypercubeFactorization.Construction

/-! Kernel-checked (`decide +kernel`, no `native_decide`) certificate for `d = 27`. -/

namespace HypercubeFactorization

set_option maxRecDepth 1000000
set_option maxHeartbeats 0

theorem global27 : checkGlobal data27 = true := by decide +kernel

theorem chunk27_0 : checkRange data27 0 7 = true := by decide +kernel
theorem chunk27_1 : checkRange data27 7 1 = true := by decide +kernel
theorem chunk27_2 : allR (checkPair data27 8) 0 8 = true := by decide +kernel
theorem chunk27_3 : allR (checkPair data27 9) 0 8 = true := by decide +kernel
theorem chunk27_4 : allR (checkPair data27 9) 8 1 = true := by decide +kernel
theorem chunk27_5 : allR (checkPair data27 10) 0 8 = true := by decide +kernel
theorem chunk27_6 : allR (checkPair data27 10) 8 2 = true := by decide +kernel
theorem chunk27_7 : allR (checkPair data27 11) 0 8 = true := by decide +kernel
theorem chunk27_8 : allR (checkPair data27 11) 8 3 = true := by decide +kernel
theorem chunk27_9 : allR (checkPair data27 12) 0 8 = true := by decide +kernel
theorem chunk27_10 : allR (checkPair data27 12) 8 3 = true := by decide +kernel
theorem chunk27_11 : allR (checkPair data27 12) 11 1 = true := by decide +kernel
theorem chunk27_12 : allR (checkPair data27 13) 0 8 = true := by decide +kernel
theorem chunk27_13 : allR (checkPair data27 13) 8 3 = true := by decide +kernel
theorem chunk27_14 : allR (checkPair data27 13) 11 2 = true := by decide +kernel
theorem chunk27_15 : allR (checkPair data27 14) 0 8 = true := by decide +kernel
theorem chunk27_16 : allR (checkPair data27 14) 8 3 = true := by decide +kernel
theorem chunk27_17 : allR (checkPair data27 14) 11 3 = true := by decide +kernel
theorem chunk27_18 : allR (checkPair data27 15) 0 8 = true := by decide +kernel
theorem chunk27_19 : allR (checkPair data27 15) 8 3 = true := by decide +kernel
theorem chunk27_20 : allR (checkPair data27 15) 11 3 = true := by decide +kernel
theorem chunk27_21 : allR (checkPair data27 15) 14 1 = true := by decide +kernel
theorem chunk27_22 : allR (checkPair data27 16) 0 8 = true := by decide +kernel
theorem chunk27_23 : allR (checkPair data27 16) 8 3 = true := by decide +kernel
theorem chunk27_24 : allR (checkPair data27 16) 11 3 = true := by decide +kernel
theorem chunk27_25 : allR (checkPair data27 16) 14 2 = true := by decide +kernel
theorem chunk27_26 : allR (checkPair data27 17) 0 8 = true := by decide +kernel
theorem chunk27_27 : allR (checkPair data27 17) 8 3 = true := by decide +kernel
theorem chunk27_28 : allR (checkPair data27 17) 11 3 = true := by decide +kernel
theorem chunk27_29 : allR (checkPair data27 17) 14 2 = true := by decide +kernel
theorem chunk27_30 : allR (checkPair data27 17) 16 1 = true := by decide +kernel
theorem chunk27_31 : allR (checkPair data27 18) 0 8 = true := by decide +kernel
theorem chunk27_32 : allR (checkPair data27 18) 8 3 = true := by decide +kernel
theorem chunk27_33 : allR (checkPair data27 18) 11 3 = true := by decide +kernel
theorem chunk27_34 : allR (checkPair data27 18) 14 2 = true := by decide +kernel
theorem chunk27_35 : allR (checkPair data27 18) 16 2 = true := by decide +kernel
theorem chunk27_36 : allR (checkPair data27 19) 0 8 = true := by decide +kernel
theorem chunk27_37 : allR (checkPair data27 19) 8 3 = true := by decide +kernel
theorem chunk27_38 : allR (checkPair data27 19) 11 3 = true := by decide +kernel
theorem chunk27_39 : allR (checkPair data27 19) 14 2 = true := by decide +kernel
theorem chunk27_40 : allR (checkPair data27 19) 16 2 = true := by decide +kernel
theorem chunk27_41 : allR (checkPair data27 19) 18 1 = true := by decide +kernel
theorem chunk27_42 : allR (checkPair data27 20) 0 8 = true := by decide +kernel
theorem chunk27_43 : allR (checkPair data27 20) 8 3 = true := by decide +kernel
theorem chunk27_44 : allR (checkPair data27 20) 11 3 = true := by decide +kernel
theorem chunk27_45 : allR (checkPair data27 20) 14 2 = true := by decide +kernel
theorem chunk27_46 : allR (checkPair data27 20) 16 2 = true := by decide +kernel
theorem chunk27_47 : allR (checkPair data27 20) 18 2 = true := by decide +kernel
theorem chunk27_48 : allR (checkPair data27 21) 0 8 = true := by decide +kernel
theorem chunk27_49 : allR (checkPair data27 21) 8 3 = true := by decide +kernel
theorem chunk27_50 : allR (checkPair data27 21) 11 3 = true := by decide +kernel
theorem chunk27_51 : allR (checkPair data27 21) 14 2 = true := by decide +kernel
theorem chunk27_52 : allR (checkPair data27 21) 16 2 = true := by decide +kernel
theorem chunk27_53 : allR (checkPair data27 21) 18 2 = true := by decide +kernel
theorem chunk27_54 : allR (checkPair data27 21) 20 1 = true := by decide +kernel
theorem chunk27_55 : allR (checkPair data27 22) 0 8 = true := by decide +kernel
theorem chunk27_56 : allR (checkPair data27 22) 8 3 = true := by decide +kernel
theorem chunk27_57 : allR (checkPair data27 22) 11 3 = true := by decide +kernel
theorem chunk27_58 : allR (checkPair data27 22) 14 2 = true := by decide +kernel
theorem chunk27_59 : allR (checkPair data27 22) 16 2 = true := by decide +kernel
theorem chunk27_60 : allR (checkPair data27 22) 18 2 = true := by decide +kernel
theorem chunk27_61 : allR (checkPair data27 22) 20 2 = true := by decide +kernel
theorem chunk27_62 : allR (checkPair data27 23) 0 8 = true := by decide +kernel
theorem chunk27_63 : allR (checkPair data27 23) 8 3 = true := by decide +kernel
theorem chunk27_64 : allR (checkPair data27 23) 11 3 = true := by decide +kernel
theorem chunk27_65 : allR (checkPair data27 23) 14 2 = true := by decide +kernel
theorem chunk27_66 : allR (checkPair data27 23) 16 2 = true := by decide +kernel
theorem chunk27_67 : allR (checkPair data27 23) 18 2 = true := by decide +kernel
theorem chunk27_68 : allR (checkPair data27 23) 20 2 = true := by decide +kernel
theorem chunk27_69 : allR (checkPair data27 23) 22 1 = true := by decide +kernel
theorem chunk27_70 : allR (checkPair data27 24) 0 8 = true := by decide +kernel
theorem chunk27_71 : allR (checkPair data27 24) 8 3 = true := by decide +kernel
theorem chunk27_72 : allR (checkPair data27 24) 11 3 = true := by decide +kernel
theorem chunk27_73 : allR (checkPair data27 24) 14 2 = true := by decide +kernel
theorem chunk27_74 : allR (checkPair data27 24) 16 2 = true := by decide +kernel
theorem chunk27_75 : allR (checkPair data27 24) 18 2 = true := by decide +kernel
theorem chunk27_76 : allR (checkPair data27 24) 20 2 = true := by decide +kernel
theorem chunk27_77 : allR (checkPair data27 24) 22 2 = true := by decide +kernel
theorem chunk27_78 : allR (checkPair data27 25) 0 8 = true := by decide +kernel
theorem chunk27_79 : allR (checkPair data27 25) 8 3 = true := by decide +kernel
theorem chunk27_80 : allR (checkPair data27 25) 11 3 = true := by decide +kernel
theorem chunk27_81 : allR (checkPair data27 25) 14 2 = true := by decide +kernel
theorem chunk27_82 : allR (checkPair data27 25) 16 2 = true := by decide +kernel
theorem chunk27_83 : allR (checkPair data27 25) 18 2 = true := by decide +kernel
theorem chunk27_84 : allR (checkPair data27 25) 20 2 = true := by decide +kernel
theorem chunk27_85 : allR (checkPair data27 25) 22 2 = true := by decide +kernel
theorem chunk27_86 : allR (checkPair data27 25) 24 1 = true := by decide +kernel
theorem chunk27_87 : allR (checkPair data27 26) 0 8 = true := by decide +kernel
theorem chunk27_88 : allR (checkPair data27 26) 8 3 = true := by decide +kernel
theorem chunk27_89 : allR (checkPair data27 26) 11 3 = true := by decide +kernel
theorem chunk27_90 : allR (checkPair data27 26) 14 2 = true := by decide +kernel
theorem chunk27_91 : allR (checkPair data27 26) 16 2 = true := by decide +kernel
theorem chunk27_92 : allR (checkPair data27 26) 18 2 = true := by decide +kernel
theorem chunk27_93 : allR (checkPair data27 26) 20 2 = true := by decide +kernel
theorem chunk27_94 : allR (checkPair data27 26) 22 2 = true := by decide +kernel
theorem chunk27_95 : allR (checkPair data27 26) 24 2 = true := by decide +kernel

theorem all27 : checkRange data27 0 27 = true := (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_zero data27) chunk27_0) chunk27_1) (checkRange_one (D := data27) (s3 := 8) chunk27_2)) (checkRange_one (D := data27) (s3 := 9) (allR_append chunk27_3 chunk27_4))) (checkRange_one (D := data27) (s3 := 10) (allR_append chunk27_5 chunk27_6))) (checkRange_one (D := data27) (s3 := 11) (allR_append chunk27_7 chunk27_8))) (checkRange_one (D := data27) (s3 := 12) (allR_append (allR_append chunk27_9 chunk27_10) chunk27_11))) (checkRange_one (D := data27) (s3 := 13) (allR_append (allR_append chunk27_12 chunk27_13) chunk27_14))) (checkRange_one (D := data27) (s3 := 14) (allR_append (allR_append chunk27_15 chunk27_16) chunk27_17))) (checkRange_one (D := data27) (s3 := 15) (allR_append (allR_append (allR_append chunk27_18 chunk27_19) chunk27_20) chunk27_21))) (checkRange_one (D := data27) (s3 := 16) (allR_append (allR_append (allR_append chunk27_22 chunk27_23) chunk27_24) chunk27_25))) (checkRange_one (D := data27) (s3 := 17) (allR_append (allR_append (allR_append (allR_append chunk27_26 chunk27_27) chunk27_28) chunk27_29) chunk27_30))) (checkRange_one (D := data27) (s3 := 18) (allR_append (allR_append (allR_append (allR_append chunk27_31 chunk27_32) chunk27_33) chunk27_34) chunk27_35))) (checkRange_one (D := data27) (s3 := 19) (allR_append (allR_append (allR_append (allR_append (allR_append chunk27_36 chunk27_37) chunk27_38) chunk27_39) chunk27_40) chunk27_41))) (checkRange_one (D := data27) (s3 := 20) (allR_append (allR_append (allR_append (allR_append (allR_append chunk27_42 chunk27_43) chunk27_44) chunk27_45) chunk27_46) chunk27_47))) (checkRange_one (D := data27) (s3 := 21) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk27_48 chunk27_49) chunk27_50) chunk27_51) chunk27_52) chunk27_53) chunk27_54))) (checkRange_one (D := data27) (s3 := 22) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk27_55 chunk27_56) chunk27_57) chunk27_58) chunk27_59) chunk27_60) chunk27_61))) (checkRange_one (D := data27) (s3 := 23) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk27_62 chunk27_63) chunk27_64) chunk27_65) chunk27_66) chunk27_67) chunk27_68) chunk27_69))) (checkRange_one (D := data27) (s3 := 24) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk27_70 chunk27_71) chunk27_72) chunk27_73) chunk27_74) chunk27_75) chunk27_76) chunk27_77))) (checkRange_one (D := data27) (s3 := 25) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk27_78 chunk27_79) chunk27_80) chunk27_81) chunk27_82) chunk27_83) chunk27_84) chunk27_85) chunk27_86))) (checkRange_one (D := data27) (s3 := 26) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk27_87 chunk27_88) chunk27_89) chunk27_90) chunk27_91) chunk27_92) chunk27_93) chunk27_94) chunk27_95)))

/-- `Q_27` has a 1-factorization in which every union of 3 distinct factors is connected (kernel-checked). -/
theorem goodR27 : GoodR 27 3 := goodR_of_checkRange global27 all27

end HypercubeFactorization
