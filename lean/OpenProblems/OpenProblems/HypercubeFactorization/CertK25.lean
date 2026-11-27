import OpenProblems.HypercubeFactorization.Data25
import OpenProblems.HypercubeFactorization.Construction

/-! Kernel-checked (`decide +kernel`, no `native_decide`) certificate for `d = 25`. -/

namespace HypercubeFactorization

set_option maxRecDepth 1000000
set_option maxHeartbeats 0

theorem global25 : checkGlobal data25 = true := by decide +kernel

theorem chunk25_0 : checkRange data25 0 7 = true := by decide +kernel
theorem chunk25_1 : checkRange data25 7 1 = true := by decide +kernel
theorem chunk25_2 : allR (checkPair data25 8) 0 8 = true := by decide +kernel
theorem chunk25_3 : allR (checkPair data25 9) 0 8 = true := by decide +kernel
theorem chunk25_4 : allR (checkPair data25 9) 8 1 = true := by decide +kernel
theorem chunk25_5 : allR (checkPair data25 10) 0 8 = true := by decide +kernel
theorem chunk25_6 : allR (checkPair data25 10) 8 2 = true := by decide +kernel
theorem chunk25_7 : allR (checkPair data25 11) 0 8 = true := by decide +kernel
theorem chunk25_8 : allR (checkPair data25 11) 8 3 = true := by decide +kernel
theorem chunk25_9 : allR (checkPair data25 12) 0 8 = true := by decide +kernel
theorem chunk25_10 : allR (checkPair data25 12) 8 3 = true := by decide +kernel
theorem chunk25_11 : allR (checkPair data25 12) 11 1 = true := by decide +kernel
theorem chunk25_12 : allR (checkPair data25 13) 0 8 = true := by decide +kernel
theorem chunk25_13 : allR (checkPair data25 13) 8 3 = true := by decide +kernel
theorem chunk25_14 : allR (checkPair data25 13) 11 2 = true := by decide +kernel
theorem chunk25_15 : allR (checkPair data25 14) 0 8 = true := by decide +kernel
theorem chunk25_16 : allR (checkPair data25 14) 8 3 = true := by decide +kernel
theorem chunk25_17 : allR (checkPair data25 14) 11 3 = true := by decide +kernel
theorem chunk25_18 : allR (checkPair data25 15) 0 8 = true := by decide +kernel
theorem chunk25_19 : allR (checkPair data25 15) 8 3 = true := by decide +kernel
theorem chunk25_20 : allR (checkPair data25 15) 11 3 = true := by decide +kernel
theorem chunk25_21 : allR (checkPair data25 15) 14 1 = true := by decide +kernel
theorem chunk25_22 : allR (checkPair data25 16) 0 8 = true := by decide +kernel
theorem chunk25_23 : allR (checkPair data25 16) 8 3 = true := by decide +kernel
theorem chunk25_24 : allR (checkPair data25 16) 11 3 = true := by decide +kernel
theorem chunk25_25 : allR (checkPair data25 16) 14 2 = true := by decide +kernel
theorem chunk25_26 : allR (checkPair data25 17) 0 8 = true := by decide +kernel
theorem chunk25_27 : allR (checkPair data25 17) 8 3 = true := by decide +kernel
theorem chunk25_28 : allR (checkPair data25 17) 11 3 = true := by decide +kernel
theorem chunk25_29 : allR (checkPair data25 17) 14 2 = true := by decide +kernel
theorem chunk25_30 : allR (checkPair data25 17) 16 1 = true := by decide +kernel
theorem chunk25_31 : allR (checkPair data25 18) 0 8 = true := by decide +kernel
theorem chunk25_32 : allR (checkPair data25 18) 8 3 = true := by decide +kernel
theorem chunk25_33 : allR (checkPair data25 18) 11 3 = true := by decide +kernel
theorem chunk25_34 : allR (checkPair data25 18) 14 2 = true := by decide +kernel
theorem chunk25_35 : allR (checkPair data25 18) 16 2 = true := by decide +kernel
theorem chunk25_36 : allR (checkPair data25 19) 0 8 = true := by decide +kernel
theorem chunk25_37 : allR (checkPair data25 19) 8 3 = true := by decide +kernel
theorem chunk25_38 : allR (checkPair data25 19) 11 3 = true := by decide +kernel
theorem chunk25_39 : allR (checkPair data25 19) 14 2 = true := by decide +kernel
theorem chunk25_40 : allR (checkPair data25 19) 16 2 = true := by decide +kernel
theorem chunk25_41 : allR (checkPair data25 19) 18 1 = true := by decide +kernel
theorem chunk25_42 : allR (checkPair data25 20) 0 8 = true := by decide +kernel
theorem chunk25_43 : allR (checkPair data25 20) 8 3 = true := by decide +kernel
theorem chunk25_44 : allR (checkPair data25 20) 11 3 = true := by decide +kernel
theorem chunk25_45 : allR (checkPair data25 20) 14 2 = true := by decide +kernel
theorem chunk25_46 : allR (checkPair data25 20) 16 2 = true := by decide +kernel
theorem chunk25_47 : allR (checkPair data25 20) 18 2 = true := by decide +kernel
theorem chunk25_48 : allR (checkPair data25 21) 0 8 = true := by decide +kernel
theorem chunk25_49 : allR (checkPair data25 21) 8 3 = true := by decide +kernel
theorem chunk25_50 : allR (checkPair data25 21) 11 3 = true := by decide +kernel
theorem chunk25_51 : allR (checkPair data25 21) 14 2 = true := by decide +kernel
theorem chunk25_52 : allR (checkPair data25 21) 16 2 = true := by decide +kernel
theorem chunk25_53 : allR (checkPair data25 21) 18 2 = true := by decide +kernel
theorem chunk25_54 : allR (checkPair data25 21) 20 1 = true := by decide +kernel
theorem chunk25_55 : allR (checkPair data25 22) 0 8 = true := by decide +kernel
theorem chunk25_56 : allR (checkPair data25 22) 8 3 = true := by decide +kernel
theorem chunk25_57 : allR (checkPair data25 22) 11 3 = true := by decide +kernel
theorem chunk25_58 : allR (checkPair data25 22) 14 2 = true := by decide +kernel
theorem chunk25_59 : allR (checkPair data25 22) 16 2 = true := by decide +kernel
theorem chunk25_60 : allR (checkPair data25 22) 18 2 = true := by decide +kernel
theorem chunk25_61 : allR (checkPair data25 22) 20 2 = true := by decide +kernel
theorem chunk25_62 : allR (checkPair data25 23) 0 8 = true := by decide +kernel
theorem chunk25_63 : allR (checkPair data25 23) 8 3 = true := by decide +kernel
theorem chunk25_64 : allR (checkPair data25 23) 11 3 = true := by decide +kernel
theorem chunk25_65 : allR (checkPair data25 23) 14 2 = true := by decide +kernel
theorem chunk25_66 : allR (checkPair data25 23) 16 2 = true := by decide +kernel
theorem chunk25_67 : allR (checkPair data25 23) 18 2 = true := by decide +kernel
theorem chunk25_68 : allR (checkPair data25 23) 20 2 = true := by decide +kernel
theorem chunk25_69 : allR (checkPair data25 23) 22 1 = true := by decide +kernel
theorem chunk25_70 : allR (checkPair data25 24) 0 8 = true := by decide +kernel
theorem chunk25_71 : allR (checkPair data25 24) 8 3 = true := by decide +kernel
theorem chunk25_72 : allR (checkPair data25 24) 11 3 = true := by decide +kernel
theorem chunk25_73 : allR (checkPair data25 24) 14 2 = true := by decide +kernel
theorem chunk25_74 : allR (checkPair data25 24) 16 2 = true := by decide +kernel
theorem chunk25_75 : allR (checkPair data25 24) 18 2 = true := by decide +kernel
theorem chunk25_76 : allR (checkPair data25 24) 20 2 = true := by decide +kernel
theorem chunk25_77 : allR (checkPair data25 24) 22 2 = true := by decide +kernel

theorem all25 : checkRange data25 0 25 = true := (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_zero data25) chunk25_0) chunk25_1) (checkRange_one (D := data25) (s3 := 8) chunk25_2)) (checkRange_one (D := data25) (s3 := 9) (allR_append chunk25_3 chunk25_4))) (checkRange_one (D := data25) (s3 := 10) (allR_append chunk25_5 chunk25_6))) (checkRange_one (D := data25) (s3 := 11) (allR_append chunk25_7 chunk25_8))) (checkRange_one (D := data25) (s3 := 12) (allR_append (allR_append chunk25_9 chunk25_10) chunk25_11))) (checkRange_one (D := data25) (s3 := 13) (allR_append (allR_append chunk25_12 chunk25_13) chunk25_14))) (checkRange_one (D := data25) (s3 := 14) (allR_append (allR_append chunk25_15 chunk25_16) chunk25_17))) (checkRange_one (D := data25) (s3 := 15) (allR_append (allR_append (allR_append chunk25_18 chunk25_19) chunk25_20) chunk25_21))) (checkRange_one (D := data25) (s3 := 16) (allR_append (allR_append (allR_append chunk25_22 chunk25_23) chunk25_24) chunk25_25))) (checkRange_one (D := data25) (s3 := 17) (allR_append (allR_append (allR_append (allR_append chunk25_26 chunk25_27) chunk25_28) chunk25_29) chunk25_30))) (checkRange_one (D := data25) (s3 := 18) (allR_append (allR_append (allR_append (allR_append chunk25_31 chunk25_32) chunk25_33) chunk25_34) chunk25_35))) (checkRange_one (D := data25) (s3 := 19) (allR_append (allR_append (allR_append (allR_append (allR_append chunk25_36 chunk25_37) chunk25_38) chunk25_39) chunk25_40) chunk25_41))) (checkRange_one (D := data25) (s3 := 20) (allR_append (allR_append (allR_append (allR_append (allR_append chunk25_42 chunk25_43) chunk25_44) chunk25_45) chunk25_46) chunk25_47))) (checkRange_one (D := data25) (s3 := 21) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk25_48 chunk25_49) chunk25_50) chunk25_51) chunk25_52) chunk25_53) chunk25_54))) (checkRange_one (D := data25) (s3 := 22) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk25_55 chunk25_56) chunk25_57) chunk25_58) chunk25_59) chunk25_60) chunk25_61))) (checkRange_one (D := data25) (s3 := 23) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk25_62 chunk25_63) chunk25_64) chunk25_65) chunk25_66) chunk25_67) chunk25_68) chunk25_69))) (checkRange_one (D := data25) (s3 := 24) (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append (allR_append chunk25_70 chunk25_71) chunk25_72) chunk25_73) chunk25_74) chunk25_75) chunk25_76) chunk25_77)))

/-- `Q_25` has a 1-factorization in which every union of 3 distinct factors is connected (kernel-checked). -/
theorem goodR25 : GoodR 25 3 := goodR_of_checkRange global25 all25

end HypercubeFactorization
