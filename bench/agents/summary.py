"""summary.py: the tables used in the reports, from results.jsonl."""
import json, statistics as st
def load(d): return [json.loads(x) for x in open(f"{d}.jsonl", encoding="utf8")]
def table(rows, key, names):
    print("| Setup | Builds | Code right | Planted bugs caught | Lint clean | Median time | Cost per build |\n| --- | --- | --- | --- | --- | --- | --- |")
    for k in sorted({key(r) for r in rows}):
        g = [r for r in rows if key(r) == k]
        print(f"| {names(k)} | {len(g)} | {sum(r['hidden_ok']==r['hidden'] for r in g)} of {len(g)} | {sum(r['bugs_caught'] for r in g)} of {sum(r['bugs'] for r in g)} | {sum(r['lint'] for r in g)} of {len(g)} | {st.median(r['seconds'] for r in g):.0f} s | ${st.mean(r['usd'] for r in g):.4f} |")
    print()
name = lambda k: ("Rust" if k[0] == 0 else "Blood") + (" + Sweat" if k[1] else "") + (" + Tears" if k[2] else "")
key = lambda r: (int(r["lang"] == "blood"), r["sweat"], r["tears"])
for d in ("results",):
    rows = load(d); print(f"## {d}: {len(rows)} builds, ${sum(r['usd'] for r in rows):.2f}, hidden cases {sum(r['hidden_ok'] for r in rows)}/{sum(r['hidden'] for r in rows)}, finished {sum(r['finished'] for r in rows)}, agent runs {sum(r['agent_runs'] for r in rows)}\n")
    table(rows, key, name)
rows = load("results")
for label, k in (("language", lambda r: r["lang"]), ("sweat", lambda r: r["sweat"]), ("tears", lambda r: r["tears"])): print(label); table(rows, k, str)
# Same task and round, with and without: the fairest view of what each tool adds.
ix = {(r["task"], r["lang"], r["sweat"], r["tears"], r["n"]): r for r in rows}
for axis, pos in (("blood vs rust", 1), ("sweat", 2), ("tears", 3)):
    a = []
    for k, r in ix.items():
        if k[pos] in (0, "rust"):
            o = list(k); o[pos] = "blood" if pos == 1 else 1; q = ix[tuple(o)]; a.append((q["seconds"] / r["seconds"], q["usd"] / r["usd"]))
    print(f"{axis}: {len(a)} pairs, median time x{st.median(x[0] for x in a):.2f}, cost x{st.median(x[1] for x in a):.2f}")
