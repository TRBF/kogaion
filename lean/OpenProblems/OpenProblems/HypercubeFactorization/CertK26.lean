import OpenProblems.HypercubeFactorization.Data26
import OpenProblems.HypercubeFactorization.Construction

/-! Kernel-checked (`decide +kernel`, no `native_decide`) certificate for `d = 26`. -/

namespace HypercubeFactorization

set_option maxRecDepth 1000000
set_option maxHeartbeats 0

theorem global26 : checkGlobal data26 = true := by decide +kernel

theorem chunk26_0 : checkRange data26 0 7 = true := by decide +kernel
theorem chunk26_1 : checkRange data26 7 1 = true := by decide +kernel
theorem chunk26_2 : allR (checkPair data26 8) 0 8 = true := by decide +kernel
theorem chunk26_3 : allR (checkPair data26 9) 0 8 = true := by decide +kernel
theorem chunk26_4 : allR (checkPair data26 9) 8 1 = true := by decide +kernel
theorem chunk26_5 : allR (checkPair data26 10) 0 8 = true := by decide +kernel
theorem chunk26_6 : allR (checkPair data26 10) 8 2 = true := by decide +kernel
theorem chunk26_7 : allR (checkPair data26 11) 0 8 = true := by decide +kernel
theorem chunk26_8 : allR (checkPair data26 11) 8 3 = true := by decide +kernel
theorem chunk26_9 : allR (checkPair data26 12) 0 8 = true := by decide +kernel
theorem chunk26_10 : allR (checkPair data26 12) 8 3 = true := by decide +kernel
theorem chunk26_11 : allR (checkPair data26 12) 11 1 = true := by decide +kernel
theorem chunk26_12 : allR (checkPair data26 13) 0 8 = true := by decide +kernel
theorem chunk26_13 : allR (checkPair data26 13) 8 3 = true := by decide +kernel
theorem chunk26_14 : allR (checkPair data26 13) 11 2 = true := by decide +kernel
theorem chunk26_15 : allR (checkPair data26 14) 0 8 = true := by decide +kernel
theorem chunk26_16 : allR (checkPair data26 14) 8 3 = true := by decide +kernel
theorem chunk26_17 : allR (checkPair data26 14) 11 3 = true := by decide +kernel
theorem chunk26_18 : allR (checkPair data26 15) 0 8 = true := by decide +kernel
theorem chunk26_19 : allR (checkPair data26 15) 8 3 = true := by decide +kernel
theorem chunk26_20 : allR (checkPair data26 15) 11 3 = true := by decide +kernel
theorem chunk26_21 : allR (checkPair data26 15) 14 1 = true := by decide +kernel
theorem chunk26_22 : allR (checkPair data26 16) 0 8 = true := by decide +kernel
theorem chunk26_23 : allR (checkPair data26 16) 8 3 = true := by decide +kernel
theorem chunk26_24 : allR (checkPair data26 16) 11 3 = true := by decide +kernel
theorem chunk26_25 : allR (checkPair data26 16) 14 2 = true := by decide +kernel
theorem chunk26_26 : allR (checkPair data26 17) 0 8 = true := by decide +kernel
theorem chunk26_27 : allR (checkPair data26 17) 8 3 = true := by decide +kernel
theorem chunk26_28 : allR (checkPair data26 17) 11 3 = true := by decide +kernel
theorem chunk26_29 : allR (checkPair data26 17) 14 2 = true := by decide +kernel
theorem chunk26_30 : allR (checkPair data26 17) 16 1 = true := by decide +kernel
theorem chunk26_31 : allR (checkPair data26 18) 0 8 = true := by decide +kernel
theorem chunk26_32 : allR (checkPair data26 18) 8 3 = true := by decide +kernel
theorem chunk26_33 : allR (checkPair data26 18) 11 3 = true := by decide +kernel
theorem chunk26_34 : allR (checkPair data26 18) 14 2 = true := by decide +kernel
theorem chunk26_35 : allR (checkPair data26 18) 16 2 = true := by decide +kernel
theorem chunk26_36 : allR (checkPair data26 19) 0 8 = true := by decide +kernel
theorem chunk26_37 : allR (checkPair data26 19) 8 3 = true := by decide +kernel
theorem chunk26_38 : allR (checkPair data26 19) 11 3 = true := by decide +kernel
theorem chunk26_39 : allR (checkPair data26 19) 14 2 = true := by decide +kernel
theorem chunk26_40 : allR (checkPair data26 19) 16 2 = true := by decide +kernel
theorem chunk26_41 : allR (checkPair data26 19) 18 1 = true := by decide +kernel
theorem chunk26_42 : allR (checkPair data26 20) 0 8 = true := by decide +kernel
theorem chunk26_43 : allR (checkPair data26 20) 8 3 = true := by decide +kernel
theorem chunk26_44 : allR (checkPair data26 20) 11 3 = true := by decide +kernel
theorem chunk26_45 : allR (checkPair data26 20) 14 2 = true := by decide +kernel
theorem chunk26_46 : allR (checkPair data26 20) 16 2 = true := by decide +kernel
theorem chunk26_47 : allR (checkPair data26 20) 18 2 = true := by decide +kernel
theorem chunk26_48 : allR (checkPair data26 21) 0 8 = true := by decide +kernel
theorem chunk26_49 : allR (checkPair data26 21) 8 3 = true := by decide +kernel
theorem chunk26_50 : allR (checkPair data26 21) 11 3 = true := by decide +kernel
theorem chunk26_51 : allR (checkPair data26 21) 14 2 = true := by decide +kernel
theorem chunk26_52 : allR (checkPair data26 21) 16 2 = true := by decide +kernel
theorem chunk26_53 : allR (checkPair data26 21) 18 2 = true := by decide +kernel
theorem chunk26_54 : allR (checkPair data26 21) 20 1 = true := by decide +kernel
theorem chunk26_55 : allR (checkPair data26 22) 0 8 = true := by decide +kernel
theorem chunk26_56 : allR (checkPair data26 22) 8 3 = true := by decide +kernel
theorem chunk26_57 : allR (checkPair data26 22) 11 3 = true := by decide +kernel
theorem chunk26_58 : allR (checkPair data26 22) 14 2 = true := by decide +kernel
theorem chunk26_59 : allR (checkPair data26 22) 16 2 = true := by decide +kernel
theorem chunk26_60 : allR (checkPair data26 22) 18 2 = true := by decide +kernel
theorem chunk26_61 : allR (checkPair data26 22) 20 2 = true := by decide +kernel
theorem chunk26_62 : allR (checkPair data26 23) 0 8 = true := by decide +kernel
theorem chunk26_63 : allR (checkPair data26 23) 8 3 = true := by decide +kernel
theorem chunk26_64 : allR (checkPair data26 23) 11 3 = true := by decide +kernel
theorem chunk26_65 : allR (checkPair data26 23) 14 2 = true := by decide +kernel
theorem chunk26_66 : allR (checkPair data26 23) 16 2 = true := by decide +kernel
theorem chunk26_67 : allR (checkPair data26 23) 18 2 = true := by decide +kernel
theorem chunk26_68 : allR (checkPair data26 23) 20 2 = true := by decide +kernel
theorem chunk26_69 : allR (checkPair data26 23) 22 1 = true := by decide +kernel
theorem chunk26_70 : allR (checkPair data26 24) 0 8 = true := by decide +kernel
theorem chunk26_71 : allR (checkPair data26 24) 8 3 = true := by decide +kernel
theorem chunk26_72 : allR (checkPair data26 24) 11 3 = true := by decide +kernel
theorem chunk26_73 : allR (checkPair data26 24) 14 2 = true := by decide +kernel
theorem chunk26_74 : allR (checkPair data26 24) 16 2 = true := by decide +kernel
theorem chunk26_75 : allR (checkPair data26 24) 18 2 = true := by decide +kernel
theorem chunk26_76 : allR (checkPair data26 24) 20 2 = true := by decide +kernel
theorem chunk26_77 : allR (checkPair data26 24) 22 2 = true := by decide +kernel
theorem chunk26_78 : allR (checkPair data26 25) 0 8 = true := by decide +kernel
theorem chunk26_79 : allR (checkPair data26 25) 8 3 = true := by decide +kernel
theorem chunk26_80 : allR (checkPair data26 25) 11 3 = true := by decide +kernel
theorem chunk26_81 : allR (checkPair data26 25) 14 2 = true := by decide +kernel
theorem chunk26_82 : allR (checkPair data26 25) 16 2 = true := by decide +kernel
theorem chunk26_83 : allR (checkPair data26 25) 18 2 = true := by decide +kernel
theorem chunk26_84 : allR (checkPair data26 25) 20 2 = true := by decide +kernel
theorem chunk26_85 : allR (checkPair data26 25) 22 2 = true := by decide +kernel
theorem chunk26_86 : allR (checkPair data26 25) 24 1 = true := by decide +kernel

theorem all26 : checkRange data26 0 26 = true := (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_zero data26) chunk26_0) chunk26_1) (checkRange_one (D := data26) (s3 := 8) chunk26_2)) (checkRange_one (D := data26) (s3 := 9) (allR_append chunk26_3 chunk26_4))) (checkRange_one (D := data26) (s3 := 10) (allR_append chunk26_5 chunk26_6))) (checkRange_one (D := data26) (s3 := 11) (allR_append chunk26_7 chunk26_8))) (checkRange_one (D := data26) (s3 := 12) (allR_append (allR_append chunk26_9 chunk26_10) chunk26_11))) (checkRange_one (D := data26) (s3 := 13) (allR_append (allR_append chunk26_12 chunk26_13) chunk26_14))) (checkRange_one (D := data26) (s3 := 14) (allR_append (allR_append chunk26_15 chunk26_16) chunk26_17))) (checkRange_one (D := data26) (s3 := 15) (allR_append (allR_append (allR_append chunk26_18 chunk26_19) chunk26_20) chunk26_21))) (checkRange_one (D := data26) (s3 := 16) (allR_append (allR_append (allR_append chunk26_22 chunk26_23) chunk26_24) chunk26_25))) (checkRange_one (D := data26) (s3 := 17) (allR_append (allR_append (allR_append (allR_append chunk26_26 chunk26_27) chunk26_28) chunk26_29) chunk26_30))) (checkRange_one (D := data26) (s3 := 18) (allR_append (allR_append (allR_append (allR_append chunk26_31 chunk26_32) chunk26_33) chunk26_34) chunk26_35))) (checkRange_one (D := data26) (s3 := 19) (allR_append (allR_append (allR_append (allR_append (allR_append chunk26_36 chunk26_37) chunk26_38) chunk26_39) chunk26_40) chunk26_41))) (checkRange_one (D := data26) (s3 := 20) (allR_append (allR_append (allR_append (allR_append (allR_append chunk26_42 chunk26_43) chunk26_44) chunk26_45) chunk26_46) chunk26_47))) (checkRange_one (D := data26) (s3 := 21) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk26_48 chunk26_49) chunk26_50) chunk26_51) chunk26_52) chunk26_53) chunk26_54))) (checkRange_one (D := data26) (s3 := 22) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk26_55 chunk26_56) chunk26_57) chunk26_58) chunk26_59) chunk26_60) chunk26_61))) (checkRange_one (D := data26) (s3 := 23) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk26_62 chunk26_63) chunk26_64) chunk26_65) chunk26_66) chunk26_67) chunk26_68) chunk26_69))) (checkRange_one (D := data26) (s3 := 24) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk26_70 chunk26_71) chunk26_72) chunk26_73) chunk26_74) chunk26_75) chunk26_76) chunk26_77))) (checkRange_one (D := data26) (s3 := 25) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk26_78 chunk26_79) chunk26_80) chunk26_81) chunk26_82) chunk26_83) chunk26_84) chunk26_85) chunk26_86)))

/-- `Q_26` has a 1-factorization in which every union of 3 distinct factors is connected (kernel-checked). -/
theorem goodR26 : GoodR 26 3 := goodR_of_checkRange global26 all26

end HypercubeFactorization
