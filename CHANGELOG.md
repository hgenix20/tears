# Changelog

Each fix bumps the patch version in `src/package.blood` and `VERSION` in `src/main.blood`.
A test fails if the two disagree.

## 0.0.17

- `verify` exits 1 for the vial of a refused seal, and says so. It used to print
  `vial OK (failed)` and exit 0, which a script could take for a pass.
- The README says that files with a name that starts with a dot are not in the digest.

## 0.0.16

- Tears seals Blood workspaces. Seal the folder that holds `workspace.blood`. The check, the
  tests and the source digest cover every package in it.
- An oath can name the packages it is about, in `packages`. Lint and the edits behind the
  crocodile tears check then stay inside those packages, so a lint warning in code you only
  use does not block the seal. The vial records which packages were linted.
- Sealing one package of a workspace by itself never worked. Now Tears says what to do.
- Added `demo-workspace/`.

## 0.0.15

- Fewer good tests are refused as crocodile tears. The seal also deletes one-line early
  returns such as `if a { return b }`, and tries up to 64 edits, up from 24.
- A refusal says which kinds of edit were tried.

## 0.0.14

- In Rust, the check for crocodile tears also edits `checked_add`, `checked_sub`,
  `checked_mul` and `checked_div`. Good overflow tests used to be blocked.

## 0.0.13

- Tears seals Rust packages, using cargo and clippy. See "Rust packages" in the README.
- The check for crocodile tears also tries flipped conditions and `+=` / `-=`, in both
  languages, so fewer good tests are blocked by mistake.
- In a vial, `blood` is now `toolchain`. Vials from earlier versions no longer verify, so
  seal again.

## 0.0.12

- First public version. Install steps, license holder, and corrected claims in the docs.

## 0.0.11

- Tears remembers. Each `tears seal` adds a stain to `.tears/stains.jsonl` in the package:
  what passed, what failed, and the failure output.
- `tears stains [target]` shows what is still failing and what was fixed. `--json` gives the
  same history to other tools.
- The package now needs the `.Clock` capability, to date each run.

## 0.0.10

- Renamed to fit the theme. There are no aliases, so rename the files and rerun the seal.
  - command `gate` is now `seal`, and `contract` is now `oath`
  - `tears.contract.json` is now `tears.oath.json`
  - the evidence bundle is now a vial, `tears.vial.json`
  - tests that notice no broken code are reported as crocodile tears
- An unknown command exits 1. It used to print help and exit 0, which a caller would have
  read as a pass.

## 0.0.9

- Each required test must fail an assertion for at least one edit to the package's code,
  tried in a scratch copy. This blocks emptied tests, tests that call code without checking
  it, and tests that compare a pure function with itself.
- Tears has its own contract and passes its own gate.

## 0.0.8

- `tears.invariants.lp` is parsed strictly. A trailing comment no longer turns a constraint
  off, and a statement the parser does not understand blocks the gate.

## 0.0.7

- A test step that fails and then passes is blocked.

## 0.0.6

- The bundle keeps the real output of a failed step. It used to say "blood failed to run".
- The end-to-end checks are Blood tests in `src/gate_tests.blood`, so `blood test` runs
  them. They replace `ci/regression.sh` and need no other package.

## 0.0.5

- The bundle records a digest of the package's files, and `verify` recomputes it. Edited,
  added, renamed or missing files now fail verification.
- `verify [bundle] [target]` takes an optional target for a package that has moved.
- The gate writes no bundle if the source changes while it runs.
- Bundles from earlier versions no longer verify. Rerun the gate.

## 0.0.4

- The scheduler keeps obligations that share a symbol on one worker. Earlier versions put
  them on different workers, where they would have collided.
- `schedule` replaces `greedy_schedule` and `search_schedule`: every plan fits on one
  worker, so there is nothing to search for.

## 0.0.3

- A requirement needs a test with exactly its name. A longer name that contains it no
  longer counts.

## 0.0.2

- The gate needs a contract. A missing, invalid or empty `tears.contract.json` blocks it,
  and the bundle records the contract status.
