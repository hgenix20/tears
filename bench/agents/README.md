# The agent benchmark

One agent writes three small functions in Blood or Rust, with and without Sweat, with and without
Tears. That's 8 setups. `results.jsonl` has the 48 builds behind the reports, and
`python summary.py` prints the tables from it.

To run it again you need Docker, Python, a Claude Code login token in `CLAUDE_CODE_OAUTH_TOKEN`,
and the built `sweat` and `tears` programs in `bin/`:

```sh
docker build -t bst-bench .
python build.py fixtures     # starter packages, hidden tests and planted bugs
./selfall.sh                 # proves the grader on the reference solutions
python bench.py short claude-haiku-5-5 2 2 short
```

The agent never sees the hidden tests or the planted bugs. They are in a different container, which
has no network.

- Agents run two at a time, and a new one waits when the computer is short of memory.
- Finished builds are kept, so the same command picks up where it stopped.
- `tests_valid` in the results is not used in the reports. It is false when an agent's tests reject
  my reference solution, and that was often because the agent had added a limit my rules don't
  mention.
- An earlier round of 24 builds used older versions of both tools and a stricter grader. It is left
  out of the tables. All 24 of those passed the hidden tests too.
