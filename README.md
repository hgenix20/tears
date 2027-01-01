# Tears

The oath-and-evidence layer for AI changes to [Blood](https://blood-lang.org) and Rust.

No change reaches a branch without a compiled oath, passing evidence, an enforced
policy, and a replayable vial. Blood makes claims about the program. Tears makes
claims about the act of building.

Tears is written in Blood. The tool that verifies Blood code is itself Blood, so the
ecosystem uses its own language.

Tears works on its own. It is also the last part of "I built this with Blood, Sweat, and
Tears": [Sweat](https://github.com/hgenix20/sweat) drives the work, Tears judges it.

## Status

v0, built against Blood 0.0.28. Blood is pre-alpha; every vial records the toolchain
version. See `DESIGN.md` for what is done and what is not.

What it adds, what it costs and what is still missing: [REPORT.md](REPORT.md).

## Quick start

Tears is built and tested with Blood 0.0.28 on Linux x86-64. Blood changes quickly, so use
that version:

```sh
curl -fsSL https://blood-lang.org/install.sh -o install.sh   # read it before running it
sh install.sh --version 0.0.28
```

```sh
./build.sh                      # check, lint, test, build ./tears
./tears version
./tears seal demo               # check/lint/test + invariants, write tears.vial.json
./tears verify tears.vial.json
./tears oath demo               # map oath requirements to real tests
./tears seal demo-rust          # the same seal on a Rust package
./tears seal demo-workspace     # two Blood packages sealed together
```

## Commands

| Command | What it does |
| --- | --- |
| `version` | tears and blood versions |
| `seal [target] [out]` | run check, lint and test (+ `tears.invariants.lp` via the solver), require an oath whose tests notice broken code, write a vial with a digest of the source |
| `verify [vial] [target]` | re-derive the result and hash, and check the source still matches; `target` overrides the recorded path. Exits 0 only for a seal that passed |
| `stains [target] [--json]` | what earlier seals found: what is still failing, how often, and what was fixed |
| `oath [target]` | map oath requirements to tests with exactly that name |
| `solve [file]` | run the search solver on a `.lp` file |
| `asp [file]` | run the reference oracle on a `.lp` file |
| `schedule [file] [workers]` | spread obligations across workers, keeping overlapping ones together |
| `bench` | the D7 planner proxy benchmark (greedy vs search, in model calls) |

## The engine

- `src/asp.blood`: Tears-LP parser + brute-force stable-model oracle (the correctness target).
- `src/solver.blood`: backtracking search with propagation, differentially tested against the oracle.
- `src/scheduler.blood`: groups overlapping obligations onto one worker, with a disjointness post-condition.
- `src/mutate.blood`: finds the code edits used to check that required tests notice.
- `src/rust.blood`: the cargo commands and reports.
- `src/stains.blood`: the history of runs.
- `src/planner.blood`: the D7 benchmark.

The solver is tested by comparing it with the oracle on known, random, and edge-case
programs.

## Names

| Name | Meaning |
| --- | --- |
| oath | the contract: what the change must do, and the test for each requirement |
| seal | run every check and record the result |
| vial | the evidence file the seal writes |
| stains | what earlier runs leave behind: the history of failures and fixes |
| crocodile tears | required tests that look real but notice no broken code |

## What the digest covers

`verify` refuses a vial when a file was changed, added or removed since the seal. Two kinds of
file are left out: vials, and anything whose name or folder starts with a dot, such as
`.gitignore`. If the build depends on a hidden file, Tears will not notice a change to it.

## Crocodile tears

A required test counts only if it can fail. The seal copies the package to a temporary
directory, edits the code (operators, numbers, strings, deleted statements), and runs the
required tests. A test that never fails an assertion blocks the seal.

- Edited code is run. If the required tests touch files or start programs, so will the
  edited version, with the same capabilities. Review those before sealing.
- A test that only crashes on broken code does not count. Assert on the result.
- Path dependencies outside the sealed folder are not copied, so such a package is blocked.
- There are at most 64 runs. A large package may need fewer, more direct required tests.

## Workspaces

To seal a Blood workspace, point Tears at the folder that holds `workspace.blood` and keep
`tears.oath.json` there. Name the packages the oath is about in `packages`:

```json
{
  "assumptions": [],
  "packages": ["tips"],
  "requirements": [{ "id": "R1", "test": "a share is rounded up" }]
}
```

| Part of the seal | What it covers |
| --- | --- |
| check, tests, source digest | every package, always |
| lint, and the edits behind crocodile tears | the packages in `packages`, or all of them if you leave it out |

- Write each package as its folder from the workspace, such as `tips` or `libs/coins`. A name
  that is not a package makes the oath invalid.
- The vial names the linted packages in its lint step, such as `lint tips`.
- A required test can live in any package, but it has to notice broken code in a listed one.
- Leave out only code you do not own. Its lint warnings will not be reported.
- Edited code is compiled with the whole workspace, so a large one takes longer to seal.
- Blood runs every command on the whole workspace, so one member cannot be sealed by itself.

## Rust packages

A folder with a `Cargo.toml` and no `package.blood` is sealed with cargo: `cargo check`,
`cargo clippy -D warnings` and `cargo test`. The oath, vial, stains and crocodile tears work
the same way. You still need Blood to build Tears, and clippy to seal.

- An oath names the test function, such as `adds` for `tests::adds`. Two tests with the same
  full name, for example in two files under `tests/`, do not count.
- A test must fail in its own code: an assertion, an unwrap, a returned error, or an
  expected panic that never came. A panic inside the code it calls does not count.
- Every cargo command is `--offline`. Run `cargo fetch` first if the package has
  dependencies.
- One package at a time. Cargo workspaces and path dependencies are not supported.

## Stains

Every seal of a package adds one entry to `.tears/stains.jsonl` inside it. Nothing is sent
anywhere.

- **Kept out of git.** Failure output can contain private paths or values, so `.tears/`
  comes with a `.gitignore` that ignores the whole folder. To share a project's stains,
  delete `.tears/.gitignore`. Tears will not put it back.
- **Limited.** The last 100 runs are kept, with up to 2000 bytes of output per failure.
- **History, not evidence.** Stains never change whether a seal passes. The vial is the
  evidence.

## Policy

The package grants `.Fs .Process .Stdio .Env .Clock` and deliberately **not** `.Net`, so
Tears itself has no way to open a connection. It does start `blood` or `cargo`, and the tests it runs
have whatever capabilities the target package grants them.

## Layout

| Path | What |
| --- | --- |
| `src/` | the Tears package (Blood) |
| `demo/`, `demo2/` | packages exercising the seal (demo2 has a failing oath) |
| `demo-rust/` | a Rust package that passes the seal |
| `demo-workspace/` | a workspace of two packages, with an oath about one of them |
| `examples/` | `.lp` programs and an obligations file |
| `DESIGN.md` | positioning, claims, scope boundaries |
| `TEST_LIST.md` | the tests each claim must pass, with kill signals |
| `build.sh` | check, lint, test, build |
| `CHANGELOG.md` | what changed in each version |

## License

MIT, matching Blood. See `LICENSE`.
