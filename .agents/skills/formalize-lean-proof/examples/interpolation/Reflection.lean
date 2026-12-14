import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

/- Companion to Reflection.tex. Model input P is a predicate on a fixed
   sequence. No geometric interpretation or degree bound is assumed globally. -/
namespace Reflection

def u (n : ℕ) : ℚ := (n : ℚ) - 2

/-- Section 0, eq:input. -/
def Cubic (w : ℕ → ℚ) : Prop :=
  ∃ a b c d : ℚ, ∀ n, w n = a + b * u n + c * (u n)^2 + d * (u n)^3

/-- thm:sum. The two symmetric sums remove the odd part. -/
theorem sum (w : ℕ → ℚ) (h : Cubic w) :
    w 0 + w 4 = 4 * (w 1 + w 3) - 6 * w 2 := by
  obtain ⟨a, b, c, d, hw⟩ := h
  have h04 : w 0 + w 4 = 2*a + 8*c := by
    rw [hw 0, hw 4]
    norm_num [u]
    ring
  have h13 : w 1 + w 3 = 2*a + 2*c := by
    rw [hw 1, hw 3]
    norm_num [u]
    ring
  have h2 : w 2 = a := by
    rw [hw 2]
    norm_num [u]
  rw [h04, h13, h2]
  ring

/-- eq:ambiguity. -/
def shifted (w : ℕ → ℚ) (r : ℚ) (n : ℕ) : ℚ :=
  w n + r * ((u n)^3 - u n)

theorem preserves (w : ℕ → ℚ) (r : ℚ) (h : Cubic w) : Cubic (shifted w r) := by
  obtain ⟨a, b, c, d, hw⟩ := h
  refine ⟨a, b-r, c, d+r, ?_⟩
  intro n
  unfold shifted
  rw [hw n]
  ring

theorem changes (w : ℕ → ℚ) (r : ℚ) :
    shifted w r 1 = w 1 ∧ shifted w r 2 = w 2 ∧ shifted w r 3 = w 3 ∧
    shifted w r 0 = w 0 - 6*r ∧ shifted w r 4 = w 4 + 6*r := by
  norm_num [shifted, u]
  repeat' first | constructor | ring

/-- prop:loss. Witnesses for the two failures of uniqueness. -/
theorem loss (w : ℕ → ℚ) (h : Cubic w) :
    ∃ v, Cubic v ∧ v 1 = w 1 ∧ v 2 = w 2 ∧ v 3 = w 3 ∧
      v 0 ≠ w 0 ∧ v 4 ≠ w 4 := by
  obtain ⟨h1, h2, h3, h0, h4⟩ := changes w 1
  refine ⟨shifted w 1, preserves w 1 h, h1, h2, h3, ?_, ?_⟩
  · rw [h0, Ne, sub_eq_self]
    norm_num
  · rw [h4, Ne, add_eq_left]
    norm_num

end Reflection

#check @Reflection.u
#print axioms Reflection.u
#check @Reflection.shifted
#print axioms Reflection.shifted
#check @Reflection.Cubic
#print axioms Reflection.Cubic
#check @Reflection.sum
#print axioms Reflection.sum
#check @Reflection.preserves
#print axioms Reflection.preserves
#check @Reflection.changes
#print axioms Reflection.changes
#check @Reflection.loss
#print axioms Reflection.loss
