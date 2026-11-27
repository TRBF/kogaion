import OpenProblems.HypercubeFactorization.Data20
import OpenProblems.HypercubeFactorization.Construction

/-! Kernel-checked (`decide +kernel`, no `native_decide`) certificate for `d = 20`. -/

namespace HypercubeFactorization

set_option maxRecDepth 1000000
set_option maxHeartbeats 0

theorem global20 : checkGlobal data20 = true := by decide +kernel

theorem chunk20_0 : checkRange data20 0 9 = true := by decide +kernel
theorem chunk20_1 : checkRange data20 9 2 = true := by decide +kernel
theorem chunk20_2 : checkRange data20 11 1 = true := by decide +kernel
theorem chunk20_3 : allR (checkPair data20 12) 0 12 = true := by decide +kernel
theorem chunk20_4 : allR (checkPair data20 13) 0 12 = true := by decide +kernel
theorem chunk20_5 : allR (checkPair data20 13) 12 1 = true := by decide +kernel
theorem chunk20_6 : allR (checkPair data20 14) 0 12 = true := by decide +kernel
theorem chunk20_7 : allR (checkPair data20 14) 12 2 = true := by decide +kernel
theorem chunk20_8 : allR (checkPair data20 15) 0 12 = true := by decide +kernel
theorem chunk20_9 : allR (checkPair data20 15) 12 3 = true := by decide +kernel
theorem chunk20_10 : allR (checkPair data20 16) 0 12 = true := by decide +kernel
theorem chunk20_11 : allR (checkPair data20 16) 12 4 = true := by decide +kernel
theorem chunk20_12 : allR (checkPair data20 17) 0 12 = true := by decide +kernel
theorem chunk20_13 : allR (checkPair data20 17) 12 5 = true := by decide +kernel
theorem chunk20_14 : allR (checkPair data20 18) 0 12 = true := by decide +kernel
theorem chunk20_15 : allR (checkPair data20 18) 12 5 = true := by decide +kernel
theorem chunk20_16 : allR (checkPair data20 18) 17 1 = true := by decide +kernel
theorem chunk20_17 : allR (checkPair data20 19) 0 12 = true := by decide +kernel
theorem chunk20_18 : allR (checkPair data20 19) 12 5 = true := by decide +kernel
theorem chunk20_19 : allR (checkPair data20 19) 17 2 = true := by decide +kernel

theorem all20 : checkRange data20 0 20 = true := (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_append (checkRange_zero data20) chunk20_0) chunk20_1) chunk20_2) (checkRange_one (D := data20) (s3 := 12) chunk20_3)) (checkRange_one (D := data20) (s3 := 13) (allR_append chunk20_4 chunk20_5))) (checkRange_one (D := data20) (s3 := 14) (allR_append chunk20_6 chunk20_7))) (checkRange_one (D := data20) (s3 := 15) (allR_append chunk20_8 chunk20_9))) (checkRange_one (D := data20) (s3 := 16) (allR_append chunk20_10 chunk20_11))) (checkRange_one (D := data20) (s3 := 17) (allR_append chunk20_12 chunk20_13))) (checkRange_one (D := data20) (s3 := 18) (allR_append (allR_append chunk20_14 chunk20_15) chunk20_16))) (checkRange_one (D := data20) (s3 := 19) (allR_append (allR_append chunk20_17 chunk20_18) chunk20_19)))

/-- `Q_20` has a 1-factorization in which every union of 3 distinct factors is connected (kernel-checked). -/
theorem goodR20 : GoodR 20 3 := goodR_of_checkRange global20 all20

end HypercubeFactorization
