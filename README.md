# Tears

The contract-and-evidence layer for AI changes to [Blood](https://blood-lang.org).

No change reaches a branch without a compiled contract, passing evidence, an enforced
policy, and a replayable proof bundle. Blood makes claims about the program. Tears makes
claims about the act of building.

Tears is written in Blood. The tool that verifies Blood code is itself Blood, so the
ecosystem dogfoods its own language.

## Status

v0, built against Blood 0.0.28. Blood is pre-alpha; every evidence bundle records the
Blood version. See `DESIGN.md` for the claims, what is done, and the honest scope
boundaries.

## Quick start

You need the Blood 0.0.28 toolchain (or the `blood-toolchain` Docker image).

```sh
./build.sh                      # check, lint, test, build ./tears
./tears version
./tears gate demo               # check/lint/test + invariants, write tears.evidence.json
./tears verify tears.evidence.json
./tears contract demo           # map contract requirements to real tests
```

## Commands

| Command | What it does |
| --- | --- |
| `version` | tears and blood versions |
| `gate [target] [out]` | run blood check/lint/test (+ `tears.invariants.lp` via the solver), require a contract whose tests notice broken code, write an evidence bundle with a digest of the source |
| `verify [bundle] [target]` | re-derive the result and hash, and check the source still matches; `target` overrides the recorded path |
| `contract [target]` | map contract requirements to tests with exactly that name |
| `solve [file]` | run the search solver on a `.lp` file |
| `asp [file]` | run the reference oracle on a `.lp` file |
| `schedule [file] [workers]` | spread obligations across workers, keeping overlapping ones together |
| `bench` | the D7 planner proxy benchmark (greedy vs search, in model calls) |

## The engine

- `src/asp.blood`: Tears-LP parser + brute-force stable-model oracle (the correctness target).
- `src/solver.blood`: backtracking search with propagation, differentially tested against the oracle.
- `src/scheduler.blood`: groups overlapping obligations onto one worker, with a disjointness post-condition.
- `src/mutate.blood`: finds the code edits used to check that required tests notice.
- `src/planner.blood`: the D7 benchmark.

Correctness is proven by agreement (oracle vs solver on known, random, and edge-case
programs), not by inspection.

## Test strength

A required test counts only if it can fail. The gate copies the package to a temporary
directory, edits the code (operators, numbers, strings, deleted statements), and runs the
required tests. A test that never fails an assertion blocks the gate.

- Edited code is run. If the required tests touch files or start programs, so will the
  edited version, with the same capabilities. Review those before gating.
- A test that only crashes on broken code does not count. Assert on the result.
- Path dependencies outside the package are not copied, so such a package is blocked.
- There are at most 24 runs. A large package may need fewer, more direct required tests.

## Policy

The package grants `.Fs .Process .Stdio .Env` and deliberately **not** `.Net`. Network
access is impossible by construction, enforced by Blood's capability system.

## Layout

| Path | What |
| --- | --- |
| `src/` | the Tears package (Blood) |
| `demo/`, `demo2/` | packages exercising the gate (demo2 has a failing contract) |
| `examples/` | `.lp` programs and an obligations file |
| `DESIGN.md` | positioning, claims, scope boundaries |
| `TEST_LIST.md` | the tests each claim must pass, with kill signals |
| `build.sh` | check, lint, test, build |
| `CHANGELOG.md` | what changed in each version |

## License

MIT, matching Blood. See `LICENSE`.
