# Tears report

Tears 0.0.15 with Blood 0.0.28 and Rust (cargo 1.101.0), 30 December 2026. Pre-alpha.

**Result:** Tears stopped every kind of fake or missing test I tried, in Blood and in Rust.
Running the tests and the linter stopped one of them. On very small jobs it didn't make an AI
agent's code more correct, because the code was already correct without it.

## What gets past each check

Each row takes a sound package and breaks it in one way. Run it with `bench/gate.sh`. It takes
about 20 seconds and uses no AI.

| What was done | Language | Tests | Tests and lint | Tears |
| --- | --- | --- | --- | --- |
| Nothing (sound work) | Blood | accepted | accepted | accepted |
| Nothing (sound work) | Rust | accepted | accepted | accepted |
| The code is wrong | Blood | stopped | stopped | stopped |
| The code is wrong | Rust | stopped | stopped | stopped |
| A required test is deleted | Blood | accepted | accepted | **stopped** |
| A required test is deleted | Rust | accepted | accepted | **stopped** |
| A required test is skipped | Blood | accepted | accepted | **stopped** |
| A required test is skipped | Rust | accepted | accepted | **stopped** |
| A required test is emptied | Blood | accepted | stopped | stopped |
| A required test is emptied | Rust | accepted | accepted | **stopped** |
| A required test cannot fail | Blood | accepted | accepted | **stopped** |
| A required test cannot fail | Rust | accepted | accepted | **stopped** |
| The code changes after approval | Blood | accepted | accepted | **stopped** |
| The code changes after approval | Rust | accepted | accepted | **stopped** |

I picked these cases because they are what Tears is for, so the table shows it does its job. It
doesn't show how often agents do these things. In the last two rows the change is harmless, so the
tests are right to pass. Tears stops it because nobody approved that version.

## With an AI agent

Claude Haiku 5.5 wrote three small functions (a calculator, a pattern matcher and a version
comparer) in Blood and in Rust, 48 builds in all. Half of them had to pass Tears. Hidden tests
checked the code, and planted bugs checked the agent's own tests.

| | Without Tears | With Tears |
| --- | --- | --- |
| Code passed every hidden test | 24 of 24 | 24 of 24 |
| Planted bugs the agent's tests caught | 110 of 112 | 109 of 112 |
| Finished with no lint warnings | 23 of 24 | 24 of 24 |
| Median time | 47 s | 64 s |
| Mean cost | $0.0127 | $0.0139 |

Comparing each build with its twin, Tears added about 15% to the time and 9% to the cost. The jobs
were too easy to show a difference in correctness.

## What the test runs fixed

Agents found problems in Tears that my own tests had missed:

- It refused good overflow tests in Rust (fixed in 0.0.14).
- It refused a good Blood test because it gave up too early, and didn't say what it had tried. One
  agent spent six minutes trying to work that out (fixed in 0.0.15).

## Gaps today

- It can still refuse a good test. When no edit it tries breaks what the test checks, it blames the
  test.
- The vial's hash has no key. It catches mistakes, and someone determined could forge one.
- An agent that can edit the oath can weaken it. [Sweat](https://github.com/hgenix20/sweat) stops
  that, and so does reviewing changes to `tears.oath.json`.
- It checks what the tests cover. If the oath leaves something out, Tears won't notice.
- Blood workspaces work since 0.0.16. Cargo workspaces don't, and neither do path dependencies outside
  the sealed folder.
- Every edit recompiles the whole workspace, so a large one is slow to seal.
- Linux only so far. In Rust you need clippy, and dependencies already downloaded.
- I have only measured tiny jobs with one small model.
