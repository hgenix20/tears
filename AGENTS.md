# AGENTS.md

This file is for AI agents working on Tears.

## Ground rules

- Tears is written in Blood (0.0.28). Use `blood check`, `blood lint`, `blood test` after
  every change. `blood lint` must end at 0 findings.
- Blood syntax notes that bite: `let` not `let mut`; `test` is a keyword (use a rename or
  `r#test`); postfix `?` attaches directly to `)` with no dot; params are read borrows, so
  `move` or `.clone()` before moving them into a struct; a failing call must be handled
  with `?`, `try/catch` naming the failures, or `??`.
- Keep the capability list in `src/package.blood` free of `.Net`.
- Do not add dependencies that pull in networking.

## Before you call it done

1. `blood check`, `blood lint`, `blood test` all pass.
   The tests tagged `rust` need cargo and clippy. Without them, use `--skip-tag rust`.
2. `blood build tears.main -o ../tears` succeeds.
3. `../tears seal demo` and `../tears verify tears.vial.json` behave as expected.
4. `./tears seal src` passes: Tears meets its own oath.
5. Bump the version in `src/package.blood` and `VERSION` in `src/main.blood` by one patch
   (0.0.9 to 0.0.10) and add a `CHANGELOG.md` entry.
6. If you changed a claim, update `DESIGN.md` and the matching test in `TEST_LIST.md`.
