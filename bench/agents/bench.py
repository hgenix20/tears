"""bench.py OUT MODEL REPEATS WORKERS PROMPT [TASK...]: run every setup, then grade each result offline.

PROMPT is "full" (names the tests to write and the commands that must pass) or "short" (asks for
the function and tests, and leaves the rest to the tools).
"""
import concurrent.futures as cf, ctypes, itertools, json, os, random, subprocess, sys, threading, time
from tasks import TASKS
HERE = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
IMAGE = "bst-bench"

MIN_FREE_MB = 900
gate = threading.Lock()

def free_mb():
    """Free memory on the host. Only Windows is checked; elsewhere the container limit applies."""
    if os.name != "nt": return MIN_FREE_MB
    class Status(ctypes.Structure):
        _fields_ = [("size", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in ("total", "free", "tp", "ap", "tv", "av", "x")]
    s = Status(size=ctypes.sizeof(Status))
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s))
    return s.free // 2**20

def wait_for_memory():
    with gate:
        while free_mb() < MIN_FREE_MB: time.sleep(5)
        time.sleep(2)  # let the last container claim its share first

def prompt(task, lang, style):
    t = TASKS[task]
    name, code, spec = ("Rust", "src/lib.rs", "tests/spec.rs") if lang == "rust" else ("Blood", "lib.blood", "spec_tests.blood")
    guide = "" if lang == "rust" else "\nBlood is a new language. `blood guide` explains it, and `blood guide language` lists the syntax.\n"
    return (f"Write a small {name} function in this package:\n\n    {t[lang]}\n\n{t['rules']}\n\n"
            f"Put the code in {code}, replacing the stub, and tests in {spec}"
            + (f". Include tests with exactly these names: {', '.join(t['tests'])}" if style == "full" else "") + f".\n{guide}").strip()

def docker(args, mounts, env=(), net="bridge", limit=1500):
    cmd = ["docker", "run", "--rm", "--cpus", "3", "-m", "900m", "--network", net]
    for host, inside in mounts: cmd += ["-v", f"{host}:{inside}"]
    for e in env: cmd += ["-e", e]
    wait_for_memory()
    return subprocess.run(cmd + [IMAGE] + args, capture_output=True, text=True, encoding="utf8", timeout=limit)

def one(job):
    out, task, lang, sweat, tears, n = job
    style = sys.argv[5]
    d = f"{out}/{task}-{lang}-s{sweat}t{tears}-{n}"
    fix = f"{HERE}/fixtures/{task}-{lang}"
    if not os.path.exists(f"{d}/result.json"):
        if not os.path.exists(f"{d}/run.json"):
            os.makedirs(d, exist_ok=True)
            with open(f"{d}/prompt.txt", "w", encoding="utf8", newline="\n") as f: f.write(prompt(task, lang, style))
            m = [(f"{HERE}/{x}", f"/b/{x}:ro") for x in ("agent", "run.sh", "bin")]
            m += [(f"{fix}/start", "/start:ro"), (f"{fix}/tears.oath.json", "/oath.json:ro"), (f"{d}/prompt.txt", "/prompt.txt:ro"), (d, "/out")]
            r = docker(["bash", "/b/run.sh", task, lang, str(sweat), str(tears), style], m, ["CLAUDE_CODE_OAUTH_TOKEN", "MODEL"])
            if not os.path.exists(f"{d}/run.json"): return f"{d}: run failed {r.stderr[-300:]}"
        g = docker(["bash", "/b/grade.sh", "/job", "/fix", lang], [(f"{HERE}/grade.sh", "/b/grade.sh:ro"), (f"{d}/job", "/job:ro"), (fix, "/fix:ro")], net="none", limit=300)
        res = {"task": task, "lang": lang, "sweat": sweat, "tears": tears, "n": n, **json.load(open(f"{d}/run.json")), **json.loads(g.stdout)}
        calls = [json.loads(x) for x in open(f"{d}/agent.jsonl", encoding="utf8") if x.startswith("{")]
        res["agent_runs"] = len(calls)
        res["errors"] = [c.get("subtype") for c in calls if c.get("is_error")]
        res["usd"] = round(sum(c.get("total_cost_usd", 0) for c in calls), 4)
        res["turns"] = sum(c.get("num_turns", 0) for c in calls)
        res["output_tokens"] = sum(m.get("outputTokens", 0) for c in calls for m in c.get("modelUsage", {}).values())
        json.dump(res, open(f"{d}/result.json", "w"))
    r = json.load(open(f"{d}/result.json"))
    return f"{os.path.basename(d):28} done={r['finished']!s:5} hidden={r['hidden_ok']}/{r['hidden']} bugs={r['bugs_caught']}/{r['bugs']} valid={r['tests_valid']!s:5} lint={r['lint']!s:5} {r['seconds']}s ${r['usd']} runs={r['agent_runs']} turns={r['turns']} {r['errors'] or ''}"

def main():
    out, model, repeats, workers = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    names = sys.argv[6:] or list(TASKS)
    os.environ["MODEL"] = model
    out = f"{HERE}/runs/{out}"
    # Repeats go in blocks, each in random order, so slow patches hit every setup alike.
    jobs = []
    for n in range(1, repeats + 1):
        block = [(out, t, l, s, e, n) for t, l, s, e in itertools.product(names, ("rust", "blood"), (0, 1), (0, 1))]
        random.Random(n).shuffle(block); jobs += block
    with cf.ThreadPoolExecutor(workers) as pool:
        for f in cf.as_completed([pool.submit(one, j) for j in jobs]):
            try: print(f.result(), flush=True)
            except Exception as e: print("ERROR", repr(e)[:300], flush=True)
main()
