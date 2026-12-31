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
| `gate [target] [out]` | run blood check/lint/test (+ `tears.invariants.lp` via the solver), write a hash-sealed evidence bundle |
| `verify [bundle]` | replay the bundle: re-derive result and hash from its contents |
| `contract [target]` | map contract requirements to tests that actually exist |
| `solve [file]` | run the search solver on a `.lp` file |
| `asp [file]` | run the reference oracle on a `.lp` file |
| `schedule [file] [workers]` | disjointly schedule obligations across workers |
| `bench` | the D7 planner proxy benchmark (greedy vs search, in model calls) |

## The engine

- `src/asp.blood`: Tears-LP parser + brute-force stable-model oracle (the correctness target).
- `src/solver.blood`: backtracking search with propagation, differentially tested against the oracle.
- `src/scheduler.blood`: greedy + search disjoint scheduling with a disjointness post-condition.
- `src/planner.blood`: the D7 benchmark.

Correctness is proven by agreement (oracle vs solver on known, random, and edge-case
programs), not by inspection.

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

## License

MIT, matching Blood. See `LICENSE`.
