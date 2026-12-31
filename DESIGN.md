# Tears design

Positioning: **Tears is the contract-and-evidence layer for AI changes to Blood.**
No change reaches a branch without a compiled contract, passing evidence, an enforced
policy, and a replayable proof bundle.

Blood makes claims about the program. Tears makes claims about the act of building.

## The three layers (Blood, Tears, and the unbuilt Sweat)

- **Blood** — the language. Fast, memory-safe, typed effects, verified. It is what AI
  writes in.
- **Tears** — this tool. Evaluation, evidence, and memory. It judges and seals a change
  (contract, gate, replayable bundle). It does not build.
- **Sweat** — v0 built (narrow). The build/orchestration tool: it steers a change under
  hard budgets and stops when off-track, and only calls it done when Tears seals it. It
  drives; it does not grade. See the `sweat` repo.

Naming note: earlier work labelled this evaluation layer "Sweat". That was wrong; the
builder-vs-grader split is the whole point of the metaphor, so the grader is Tears and
Sweat remains the unbuilt builder.


## Claims and where they stand

| Claim | Status | How it is held |
| --- | --- | --- |
| Contract first | done | gate blocks without a usable contract, and every requirement needs a test with exactly its name; assumption ledger recorded in the bundle. Each such test must fail an assertion for at least one edit to the code, so an emptied test is blocked |
| Evidence-gated done | done | gate runs check/lint/test (+ solver invariants); result is only "passed" when all pass |
| Limits are enforced | partial | capability policy (no `.Net`); budgets not yet modelled as constraints |
| Blocked becomes one question | partial | gate names unmapped requirements; not yet a full question loop |
| Proof bundles replay and verify | done | `verify` re-derives result and hash from bundle contents and recomputes the source digest. The hash has no key, so it detects mistakes, not a deliberate forger. Code outside the target is not covered |
| Parallel by contract | modeled | scheduler keeps overlapping obligations on one worker; real worktrees not yet spawned |

## Engine

- `asp.blood`: Tears-LP parser plus the brute-force reference oracle (Gelfond-Lifschitz
  stable models). The oracle is the correctness target.
- `solver.blood`: a backtracking search with sound propagation, differentially tested
  against the oracle on known, random (3-atom and 5-atom), and edge-case programs.
- `scheduler.blood`: groups obligations that share a symbol and keeps each group on one
  worker, with a disjointness post-condition.
- `planner.blood`: the D7 proxy benchmark (greedy vs search, in model calls).

## Roadmap, completed

1. Contract coverage and assumption ledger in the gate (D1). done.
2. Fact hardening: preflight for non-packages, flaky quarantine on the test step,
   freshness by re-derivation (N3). done.
3. Solver earns its place (D7): benchmark in model calls shows search closes more
   coupled instances and proves unsat for free. done.
4. Bundles replay (D5) and disjoint scheduling (D6). done (scheduling modeled).
5. Engine front-end, oracle, solver, scaling tests. done.

## Scope boundaries (intentionally not faked)

- **CDCL clause learning**: the solver is DPLL-style with propagation, correct and fast
  enough for the current subset. Clause learning is a future performance change, not a
  correctness one, and is not claimed.
- **Real worktrees**: the scheduler proves a disjoint assignment; actually spawning git
  worktrees and merging through the contract is future work.
- **LLM-in-the-loop**: budgets and model calls are the benchmark's currency, but Tears
  does not yet call a model. The evidence pipeline is model-agnostic.
- **Budgets as constraints**: declared limits exist in the benchmark, not yet enforced in
  the gate.
