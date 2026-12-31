# Changelog

Each fix bumps the patch version in `src/package.blood` and `VERSION` in `src/main.blood`.
`ci/regression.sh` fails if the two disagree.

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
