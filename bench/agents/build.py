"""Writes starter packages, hidden tests and planted bugs into the folder given as argument."""
import json, os, sys
from tasks import I64, TASKS

def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf8", newline="\n") as f:
        f.write(text)

def lit(v, lang):
    if v is None: return "None" if lang == "rust" else "Option.None"
    if isinstance(v, bool): return "true" if v else "false"
    if isinstance(v, I64):
        if v == -2**63: return "i64::MIN" if lang == "rust" else "std.i64.MIN"
        return f"({v}i64)" if v < 0 else f"{v}i64"
    if isinstance(v, int): return f"{v}u64"
    if isinstance(v, str): return json.dumps(v)
    if isinstance(v, tuple): return "(" + ", ".join(lit(x, lang) for x in v) + ")"
    items = ", ".join(lit(x, lang) for x in v)
    if lang == "rust": return f"[{items}]"
    return f"[{items}].to_vec()" if v else "Vec.new<(u64, u64)>()"

def check(task, args, want, lang):
    call = [lit(a, lang) for a in args]
    if lang == "rust":
        if task == "merge": return f"assert_eq!(merge(&{call[0]}), Vec::<(u64, u64)>::from({lit(want, lang)}));"
        return f"assert_eq!({task}({', '.join(call)}), {'None' if want is None else f'Some({lit(want, lang)})'});"
    if task == "merge": return f"assert merge({call[0]}) == {lit(want, lang)}"
    if want is None: return f"assert {task}({', '.join(call)}).is_none()"
    return f"assert {task}({', '.join(call)}) == Option.Some({lit(want, lang)})"

def starter(task, lang, root):
    t = TASKS[task]
    if lang == "rust":
        put(f"{root}/Cargo.toml", '[package]\nname = "task"\nversion = "0.1.0"\nedition = "2021"\n')
        put(f"{root}/Cargo.lock", 'version = 4\n\n[[package]]\nname = "task"\nversion = "0.1.0"\n')
        unused = "".join(f"    let _ = {a};\n" for a in t["unused"])
        put(f"{root}/src/lib.rs", f"{t['rust']} {{\n{unused}    {t['stub'][0]}\n}}\n")
        put(f"{root}/tests/spec.rs", f"use task::{task};\n")
    else:
        put(f"{root}/package.blood", 'Package {\n    name: "task"\n    version: "0.1.0"\n}\n')
        unused = "".join(f"    let _ = {a}\n" for a in t["unused"])
        put(f"{root}/lib.blood", f"namespace task\n\n{t['blood']} {{\n{unused}    {t['stub'][1]}\n}}\n")
        put(f"{root}/spec_tests.blood", "namespace task\n")

def main(out):
    for task, t in TASKS.items():
        for lang, ext, i in (("rust", "rs", 1), ("blood", "blood", 3)):
            d = f"{out}/{task}-{lang}"
            starter(task, lang, f"{d}/start")
            oath = {"assumptions": [], "requirements": [{"id": f"R{n+1}", "test": x} for n, x in enumerate(t["tests"])]}
            put(f"{d}/tears.oath.json", json.dumps(oath, indent=2) + "\n")
            ref = open(f"ref/{task}.{ext}", encoding="utf8").read()
            put(f"{d}/ref.{ext}", ref)
            for n, bug in enumerate(t["bugs"]):
                assert ref.count(bug[i]) == 1, (task, lang, bug[0], ref.count(bug[i]))
                put(f"{d}/bug{n}.{ext}", ref.replace(bug[i], bug[i + 1]))
            body = f"use task::{task};\n" if lang == "rust" else "namespace task\n"
            for n, (args, want) in enumerate(t["hidden"]):
                c = check(task, args, want, lang)
                body += f"\n#[test]\nfn hidden_{n}() {{\n    {c}\n}}\n" if lang == "rust" else f'\ntest "hidden_{n}" {{\n    {c}\n}}\n'
            put(f"{d}/hidden.{ext}", body)

if __name__ == "__main__":
    main(sys.argv[1])
