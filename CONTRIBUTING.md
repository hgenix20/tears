# Contributing

Tears is built in Blood and held to the same discipline it asks of AI builders: a change
is not done until the contract passes.

## Setup

Install the Blood 0.0.28 toolchain, or use the toolchain image:

```sh
docker run --rm -it -v "$(pwd):/work" -w /work/src blood-toolchain:0.0.28 bash
```

## The gate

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
../tears gate demo
../tears verify tears.evidence.json
```

## Rules

- Every claim in `DESIGN.md` maps to a test in `TEST_LIST.md`. A claim without a passing
  test is a comment, not a feature.
- Public copy never says "correct", "bug-free", or "cannot lie". Evidence is stated as
  proven / tested / open.
- The package must keep granting no `.Net`. Network access stays impossible by
  construction.
- Facts are observations with provenance. Never assume a closed-world default for an
  unknown; emit a probe or a question.
