# Contributing

Tears is built in Blood and held to the same discipline it asks of AI builders: a change
is not done until the oath passes.

## Setup

Tears is built and tested with Blood 0.0.28 on Linux x86-64. Blood changes quickly, so use
that version:

```sh
curl -fsSL https://blood-lang.org/install.sh -o install.sh   # read it before running it
sh install.sh --version 0.0.28
```

## The seal

Before any change is "done":

```sh
cd src
blood check
blood lint      # must be 0 findings
blood test      # all pass
```

Then build and exercise the tool:

```sh
blood build tears.main -o ../tears
../tears seal demo
../tears verify tears.vial.json
```

## Rules

- Every claim in `DESIGN.md` maps to a test in `TEST_LIST.md`. A claim without a passing
  test is a comment, not a feature.
- Public copy never says "correct", "bug-free", or "cannot lie". Evidence is stated as
  proven / tested / open.
- The package must keep granting no `.Net`, so Tears itself cannot open a connection.
- Facts are observations with provenance. Never assume a closed-world default for an
  unknown; emit a probe or a question.
