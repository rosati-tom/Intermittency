"""Print self-contained Lean proof tasks. Offline, no file writes or model calls."""

import argparse
import sys
from textwrap import dedent, indent
from typing import NamedTuple


class Task(NamedTuple):
    name: str
    topic: str
    goal: str
    hint: str


TASKS = {
    "R1": Task(
        "ratio_bounds", "order",
        """∀ (u v a b c d : ℝ), 0 < a → a ≤ u → u ≤ b →
  0 < c → c ≤ v → v ≤ d →
  c / b ^ 2 ≤ v / u ^ 2 ∧ v / u ^ 2 ≤ d / a ^ 2""",
        "Compare numerators and positive squared denominators separately.",
    ),
    "R2": Task(
        "ratio_of_powers", "algebra",
        """∀ (a b r s : ℝ) (n : ℕ),
  (a * r ^ n) / (b * s ^ n) ^ 2 = (a / b ^ 2) * (r / s ^ 2) ^ n""",
        "Use mul_pow, div_pow and pow_mul or pow_right_comm. Avoid cancellation at zero.",
    ),
    "R3": Task(
        "bounded_log_error", "log",
        """∀ (x c C q : ℝ) (n : ℕ), 0 < c → 0 < C → 0 < q →
  c * q ^ n ≤ x → x ≤ C * q ^ n →
  Real.log c ≤ Real.log x - (n : ℝ) * Real.log q ∧
  Real.log x - (n : ℝ) * Real.log q ≤ Real.log C""",
        "Establish positivity, apply log monotonicity, and expand the two endpoint logs.",
    ),
    "R4": Task(
        "limit_from_bounded_error", "limits",
        """∀ (a : ℕ → ℝ) (b L lo hi : ℝ), 0 < L →
  (∀ n : ℕ, 0 < n → lo ≤ a n - (n : ℝ) * b ∧ a n - (n : ℝ) * b ≤ hi) →
  Tendsto (fun n : ℕ => a n / ((n : ℝ) * L)) atTop (𝓝 (b / L))""",
        "Squeeze eventually between b/L + (lo/L)/n and b/L + (hi/L)/n. Ignore n = 0.",
    ),
    "R5": Task(
        "identify_rate", "log",
        """∀ (lam γ r : ℝ), 1 < lam → 0 < r → γ * Real.log lam = Real.log 2 →
  Real.log (4 * r) / Real.log lam = 2 * γ - (-Real.log r / Real.log lam)""",
        "Write 4 as 2 squared. Real.log lam is strictly positive.",
    ),
    "G1": Task(
        "gap_from_three_orders", "order",
        """∀ (v w : ℝ), (1 / 2 : ℝ) ^ 2 < v → v ^ 2 < (1 / 2 : ℝ) * w →
  w ≤ v → 1 < 4 * v ∧ 4 * v < 2""",
        "Use w ≤ v to obtain v² < v/2, then use positivity of v.",
    ),
    "G2": Task(
        "gap_in_log_units", "log",
        """∀ (q lam γ : ℝ), 1 < q → q < 2 → 1 < lam →
  γ * Real.log lam = Real.log 2 →
  0 < Real.log q / Real.log lam ∧ Real.log q / Real.log lam < γ""",
        "Compare log q with 0 and log 2 before dividing by log lam.",
    ),
    "C1": Task(
        "global_cone_bound", "order",
        """∀ (f g d c K : ℝ), 0 ≤ g → 0 ≤ d → 0 < c → 0 < K →
  (g ≤ K * f → c * f ≤ d) → c * (f - g / K) ≤ d""",
        "Split on g ≤ K*f. Outside the cone the left side is nonpositive.",
    ),
    "C2": Task(
        "drift_induction", "induction",
        """∀ (g h : ℕ → ℝ) (a B L r : ℝ), 0 ≤ a → a * L + B ≤ r * L →
  g 0 ≤ L * h 0 → (∀ n, 0 ≤ h n) → (∀ n, h (n + 1) = r * h n) →
  (∀ n, g (n + 1) ≤ a * g n + B * h n) → ∀ n, g n ≤ L * h n""",
        "Induct on n. Bound the next term by (a*L+B)*h n.",
    ),
    "C3": Task(
        "retain_half", "algebra",
        """∀ (d g h L c : ℝ), 0 < L → 0 < c → g ≤ L * h →
  c * (h - g / (2 * L)) ≤ d → c / 2 * h ≤ d""",
        "Prove g/(2*L) ≤ h/2 by clearing the positive denominator.",
    ),
    "M1": Task(
        "growth_from_contraction", "order",
        """∀ (u v C q : ℝ) (n : ℕ), 0 < C → 0 < q → 0 ≤ u → 0 ≤ v →
  u ≤ C * q ^ n → 1 ≤ u ^ 2 * v →
  1 / (C * q ^ n) ^ 2 ≤ v""",
        "Here u is E[sqrt Z] and v is E[Z²]. Use monotonicity of squaring on nonnegatives.",
    ),
    "P1": Task(
        "accumulated_error", "induction",
        """∀ (h e : ℕ → ℝ) (M : ℝ), (∀ i, |h (i + 1) - h i| ≤ e i * M) →
  ∀ n, |h n - h 0| ≤ (∑ i ∈ Finset.range n, e i) * M""",
        "Induct with Finset.sum_range_succ and the triangle inequality for the last step.",
    ),
}

HEADER = """import Mathlib
open Filter
open scoped Topology BigOperators

namespace Intermittency
"""


def module(task, proof):
    return (HEADER + f"\ntheorem {task.name} :\n" + indent(task.goal, "  ") +
            " := by\n" + indent(proof, "  ") +
            f"\n\nend Intermittency\n#print axioms Intermittency.{task.name}\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("list", help="show the independent pilot assignments")
    commands.add_parser("types", help="emit a Lean file to check all proposed types")
    for name, help_text in [
        ("prompt", "print one proof-only prompt"),
        ("wrap", "put a reviewed tactic body from stdin inside the original statement"),
    ]:
        commands.add_parser(name, help=help_text).add_argument("task", choices=TASKS)
    args = parser.parse_args()
    if args.action == "list":
        for key, task in TASKS.items():
            print(f"{key}  {task.topic:10}  {task.name}")
    elif args.action == "types":
        print(HEADER)
        for key, task in TASKS.items():
            print(f"-- {key} {task.name}\nexample : Prop :=\n{indent(task.goal, '  ')}\n")
        print("end Intermittency")
    elif args.action == "prompt":
        task = TASKS[args.task]
        print(f"Task {args.task}. Supply ONLY the Lean 4 tactic lines replacing <BODY> below.")
        print("No fences, preamble, 'by', new declarations, added hypotheses or file edits.")
        print("No sorry, admit, new axioms, native_decide or metaprogramming.")
        print("If stuck, return BLOCKED with the first obstacle and a suggested sublemma.")
        print(f"Hint: {task.hint}\n")
        print(module(task, "<BODY>"), end="")
    else:
        body = dedent(sys.stdin.read()).strip("\n")
        if not body.strip() or body.lstrip().startswith(("BLOCKED", "```")):
            parser.error("expected a reviewed, nonempty tactic body without Markdown")
        # This is formatting, not a verifier or a sandbox. Do not execute model output here.
        print(module(TASKS[args.task], body), end="")


if __name__ == "__main__":
    main()
