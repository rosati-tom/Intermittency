# Formalising fourth-order intermittency in Lean

**First result.** Derive the companion note's moment-ratio formula from explicit two-sided moment bounds. Then prove those bounds and connect them to physical flatness. The first result is conditional. The model-specific construction remains a separate mathematical obligation.

Sources at revision `cc49ddf` include the [companion note](../intermittency-formula.tex) and the [long draft](../kraichnan-proof.tex). Section numbers below refer to the long draft. The [pilot](pilot.py) contains 12 proposed statements. No Lean proof is claimed by this plan.

## What the first theorem must say

For a fixed admissible nonzero profile $f$, write $U_n=\mathbb E\|f_n\|_1^2$, $V_n=\mathbb E\|f_n\|_1^4$. Start with arbitrary real sequences $U,V$. Let $\lambda>1$, $\gamma\log\lambda=\log 2$ and $\rho_4>0$. Assume **fixed positive constants independent of $n$** give the following bounds for all $n\ge0$.

$$
a\,2^{-n}\le U_n\le b\,2^{-n},\qquad
c\,\rho_4^n\le V_n\le d\,\rho_4^n.
$$

Put $Q_n=V_n/U_n^2$, $q=4\rho_4$ and $\Delta=\log q/\log\lambda$. Prove

$$
\frac{c}{b^2}q^n\le Q_n\le\frac{d}{a^2}q^n,\qquad
\left|\frac{\log Q_n}{n\log\lambda}-\Delta\right|
\le\frac{\max\{|\log(c/b^2)|,|\log(d/a^2)|\}}{n\log\lambda}
\quad(n\ge1)
$$

and the resulting limit. The estimate concerns exact expectations. It supplies no sampling error bound. Interpret $2^{-n}$ in Lean as `(1 / 2 : ℝ) ^ n`. Write the rate as $2\gamma-\tau_4$ when $\tau_4=-\log\rho_4/\log\lambda$ is identified.

Keep the quantifiers in this order when specialising to the model. Fix the velocity law, then choose **one** $\rho_4$ valid for all admissible $f$ and forcing covariances. Comparison constants may depend on the profile or forcing. A separate $\rho_4(f)$ would lose universality.

**Regression examples.** At $\lambda=2$, $\gamma=1$, take $U_n=(1/2)^n$ and $V_n=(3/8)^n$. The ratio must be $(3/2)^n$. Replacing $3/8$ by $1/4$ gives rate zero and replacing it by $1/2$ gives rate one. Both endpoints satisfy the rate theorem. Neither satisfies the strict-gap theorem.

## Proof dependencies

Each row is a result for the coordinator to assemble. A worker receives one fixed lemma inside a row. The first three rows can proceed independently.

| Result | Inputs | Work to split off | Completion test |
|---|---|---|---|
| **R. Ratio** · note p. 1, §6 | The two scalar bounds above | R1–R2 bound the quotient. R3 bounds the log error. R4 takes the limit. R5 identifies the rate. | Combine the lemmas, state the explicit error and run all three examples. |
| **C. Moment comparison** · §§6, 8 | A positive eigenfunctional, drift, integrability and a lower bound on a cone | C1–C3 below, induction on the eigenvalue identity, taking expectations, choosing constants | One comparison lemma works for both total variation and energy. |
| **P. Accumulated errors** · §7 | Two scalar recurrences and small total perturbation | P1 telescopes the errors. Bound the running maximum, absorb the error and retain a positive lower bound. | Constants work uniformly in the number of intervals. |
| **M. Normalisation** · §8 | Nonnegative square-integrable $M_n=M(f_n)$, deterministic $M_0>0$, adaptedness and $\mathbb E[M_{n+1}\mid\mathcal H_n]=M_n/2$ | Prove the martingale property of $Z_n=2^nM_n/M_0$, mean one and $\mathbb E Z_n^2=1+\mathrm{Var}(Z_n)$. | Combined with C at order two, $\mathbb E M_n=2^{-n}M_0$ identifies $\rho_2=1/2$ by uniqueness of the geometric rate. |
| **T. Homogeneous exponent** · §§6, 8 | C at orders 2 and 4, M, R | Instantiate C for $D=\lVert f\rVert_1^p$ and $D=M(f)^{p/2}$ using the same $\rho_p$ at each order. | The total variation and variance formulas have the same limit. The finite-depth quantities agree up to constant factors. |
| **G. Strict bounds** · §§6, 9 | Either contraction or strict Jensen for the lower bound and a distinct upper-bound argument | M1, G1 and G2 below. Prove each strict input independently. | $0<\Delta<\gamma$ with no assumption of that conclusion. |
| **S. Physical flatness** · §§2, 7 | Physical block estimates, P, second-moment asymptotic and the same $\rho_4$ as in T | First and last intervals, geometric sum, rounding the number of scales, removal of cutoffs at fixed $r$ | For **every** sufficiently small positive $r$, $\mathcal A(r)\asymp r^{-\Delta}$. |
| **K. Kraichnan model** · §§2–8 | The analytic results listed below | Instantiate the hypotheses of C, P, M, G and S using the actual law in the companion note. | The final statement quantifies over the physical data, with no abstract transport estimates left as premises. |

### Three reductions before the stochastic analysis

**C. Reuse the same comparison proof.** For a fixed order put $h_n=\mathbb E F(f_n)$, $g_n=\mathbb E G(f_n)$ and $d_n=\mathbb E D(f_n)$. Assume $h_0>0$, $h_{n+1}=\rho h_n$, $g_{n+1}\le a g_n+B h_n$ with $0\le a<\rho$ and $B\ge0$. Choose $L>0$ with $g_0\le Lh_0$ and $aL+B\le\rho L$. Then $g_n\le Lh_n$ by C2. For $K=2L$ suppose $D\ge c_K F$ whenever $G\le KF$, and $0\le D\le C G$ everywhere, with $G\ge0$. C1 gives the global inequality $D\ge c_K(F-G/K)$. Integrate it and use C3 to get

$$
(c_K/2)\,h_n\le d_n\le CLh_n .
$$

The coordinator must still prove $c_K>0$ for the chosen cone, measurability and integrability. This avoids indicator events and any assumption of uniform equivalence of norms.

**G. Separate the two strict inequalities.** With a common sufficiently large weight, §6 only needs the cases $\rho_2^2<\rho_4$, $\rho_4^2<\rho_2\rho_6$ and $\rho_6\le\rho_4$ for this route. G1 and G2 convert these to $0<\Delta<\gamma$. For the lower bound alone, an alternative to the first strict inequality is the homogeneous version of §9's contraction. If $\mathbb E\sqrt{Z_n}\le Cq_0^n$ with $0<q_0<1$, Hölder gives $1\le(\mathbb E\sqrt{Z_n})^2\mathbb E Z_n^2$. M1 yields growth at least $C^{-2}q_0^{-2n}$. A strict gain at just one step does not suffice.

**P and S. Prove uniform estimates.** After normalisation the recurrences have the form $g_{j+1}\le\alpha g_j+\beta h_j$ and $|h_{j+1}-h_j|\le e_jg_j$, with nonnegative data and $\alpha<1$. On a finite interval set $G_*=\max g_j$, $H_*=\max h_j$, $E=\sum e_j$. Prove $G_*\le g_0+\beta H_* /(1-\alpha)$ and $|h_j-h_0|\le E G_*$ using P1. If $\beta E/(1-\alpha)\le1/2$, absorb to bound $G_*$. Then require $E G_*\le h_0/2$ for a uniform lower bound, using the established bound and the startup constants. Keep both smallness choices visible.

For order four, $\rho_4\ge1/4$ implies $\lambda^{4(1+H)}\rho_4\ge\lambda^4>1$. Use the growing geometric sum for block $L^2$ norms and positivity for a lower bound. Track $N=\lfloor\log_\lambda(R_*/r)\rfloor$ through $R_*/\lambda<\lambda^N r\le R_*$. Estimates just on $r=\lambda^{-n}$ do not cover all $r$.

## Separate mathematical review

Start review while the scalar lemmas are being proved. Each item needs a precise statement, an informal argument checked against the draft and a list of missing library results. Ask the reviewer to try to falsify the statement first.

| Order | Obligations for the model | Question to resolve first |
|---|---|---|
| 1 | §3 coupling and §8 energy conservation | Does the uniform estimate from a stronger weighted space to a weaker one justify the required random inputs? Can the regularised pair identity pass to the limit at coincident particles? |
| 2 | §§4–6 eigenfunctional, support and orbit closure | Which arguments require only the closed linear span of an orbit, and which need the actual weak closure? Check boundedness and the order of the Girsanov and short-time limits. |
| 3 | §7 atomic startup and forcing lower bound | Can the constants be fixed uniformly in all cutoffs and the number of blocks before taking the stationary limit? |
| 4 | §2 physical law, §3 rescaling and note p. 2 | Verify the joint Fourier coupling, SDE interpretation and limit order. For the note's map use $R=h$, $\varepsilon=h^2$, $\kappa=h^{2\xi}$. For the scalar, take the remote past first and then $h\downarrow0$ at fixed $r$. |

The all-orders spectrum, the exceptional logarithm, variational brackets, large-order behaviour and explicit gap constants can follow the fourth-order result. Section 9's physical divergence argument remains a useful independent check.

## Working with two subscriptions

Use one coordinator to own the mathematics and the integrated Lean tree. A worker returns a proof body. Only the coordinator changes statements, imports or definitions. Keep account details, private transcripts and usage records outside this public project.

| Job | First choice to test | What comes back |
|---|---|---|
| A small inequality, algebra, induction | GPT-6 Luna at high effort | Tactic body for one fixed type |
| Local Mathlib lookup, finding a matching lemma | Claude Haiku or Luna | Names and types confirmed by `#check` in the pinned project |
| Harder limit, integrability or failed small proof | Claude Sonnet or GPT-6.2 Sol | A proof body or a precise obstruction |
| Formulations, missing hypotheses, assembly and review | A stronger model with the mathematician | Approved statements, dependency changes and interpretation of the result |

These are trial assignments. Lean performance has to be measured. Prefer **usage per accepted proof** over token price. Run R2, C1, R3 and C2 independently on Luna and Sonnet once the types pass. This deliberately duplicates only four tasks. Give each one initial answer and at most two repairs using the exact diagnostic. Then send the remaining tasks to the best performer for their class. If Claude is unavailable, start with Luna alone. Keep at most two active proofs initially.

Record the task, model, attempts, elapsed time, available usage deltas and accepted/rejected outcome locally. Compare each account's allowance separately. If fewer than three of four proofs pass, split the failing types into smaller lemmas before increasing concurrency. If a type is wrong or a premise is missing, return it immediately to the coordinator. The four-task threshold is a pilot decision. Repeat the experiment when moving from scalar algebra to probability or analysis.

**Scaling up.** For each new lemma, record its ID, parent result, source, exact Lean type, approved imports, already proved dependencies and one hint. Move it through proposed, type-checked, assigned, Lean-checked and integrated. Assign only items whose dependencies are integrated, except for deliberate comparison runs. Use one owner per lemma. On escalation, pass the goal and last diagnostic, leaving out the whole transcript. If a worker keeps failing at the same intermediate step, turn that step into a separate task.

### Running the pilot

**1. Prepare the project.** Set up a local Lean 4 project here with one pinned Mathlib revision, a matching `lean-toolchain` and a checked-in Lake manifest. Check that a file importing Mathlib builds. Keep the pilot in a scratch directory outside the production modules. Run the following from the repository root once the toolchain is ready.

```sh
python3 formalization/pilot.py list
scratch=$(mktemp -d)
python3 formalization/pilot.py types > "$scratch/Types.lean"
lake env lean "$scratch/Types.lean"
python3 formalization/pilot.py prompt C1
```

**2. Inspect the types and freeze them for this batch.** The type check only verifies that the propositions elaborate. The coordinator must still check that they capture the intended mathematics. The helper prints text locally and never calls a model.

**3. For Codex, use this request after preflight.**

> Use two fresh GPT-6 Luna subagents at high reasoning effort. Give one the output of `python3 formalization/pilot.py prompt C1` and the other the output for R2. Have the workers return tactics only and make no edits. As coordinator, review and check each candidate with Lean. Send back at most two diagnostics per task, then report any blocker. Do not commit or push.

**4. For Claude Code, use a Claude subscription login** and confirm the account with `/status`. An API key can override subscription billing. For a subscription-only trial, leave API keys, overage credits and automatic reload out of the workflow. In Codex check remaining usage before each batch, since existing credits can be consumed beyond the included allowance. Stop at the allowance boundary. The following optional command sends **one** prompt to Claude Code and uses its quota. The worker needs no built-in tools. Run only in a trusted workspace after confirming billing.

```sh
python3 formalization/pilot.py prompt C1 |
  claude -p --model sonnet --tools "" > "$scratch/C1.txt"
```

**5. Read the returned tactics first.** The formatter is not a sandbox. Reject commands, unreviewed automation, edited types, extra declarations or bypasses. For a reviewed C1 tactic body in `$scratch/C1.txt`, run

```sh
python3 formalization/pilot.py wrap C1 < "$scratch/C1.txt" > "$scratch/C1.lean"
lake env lean "$scratch/C1.lean"
```

**6. Verify and integrate.** The coordinator checks the original type, the diagnostics and `#print axioms`. Accept only a proof with no placeholders, no extra assumptions and dependencies confined to the standard `propext`, `Classical.choice` and `Quot.sound` or a subset. Integrate accepted proofs into the relevant module, run `lake build` with the module in the default targets, and repeat the audit on the assembled theorem. Keep a separate list of unresolved **mathematical premises**. The axiom report alone cannot detect a theorem that assumes its conclusion.

### Reference links

- [Lean projects](https://leanprover-community.github.io/install/project.html) and [validating proofs](https://lean-lang.org/doc/reference/latest/ValidatingProofs/)
- [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents) and [usage and credits](https://help.openai.com/en/articles/12642688-chatgpt-rate-card-for-plus-pro-and-business)
- [Claude Code subscriptions](https://support.claude.com/en/articles/11145838-use-claude-code-with-your-pro-max-or-ultra-plan), [CLI flags](https://code.claude.com/docs/en/cli-reference) and [plan billing for print mode](https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan)
