import json, re
from pathlib import Path

def tidy(stem):
    stem = stem.strip().lower()
    stem = re.sub(r"[^\w\s-]", "", stem)          # drop ( ) ! and other symbols
    return re.sub(r"[\s_-]+", "_", stem).strip("_")  # spaces, dashes -> _

def make_plan(folder, prefix="", number=False, pattern=None, repl=""):
    files = sorted(p for p in Path(folder).iterdir() if p.is_file() and not p.name.startswith("."))
    plan = []
    for i, p in enumerate(files, 1):
        stem = re.sub(pattern, repl, p.stem) if pattern else p.stem
        stem = f"{i:03d}" if number else tidy(stem)
        plan.append((p, p.with_name(prefix + stem + p.suffix.lower())))
    return plan

def show(plan):
    for old, new in plan:
        print(f"{old.name:<26} -> {new.name}")

def find_problems(plan):
    problems, seen = [], {}
    for old, new in plan:
        if new.name in seen:
            problems.append(f"clash: {old.name} and {seen[new.name]} -> {new.name}")
        seen[new.name] = old.name
    return problems

def apply(plan, log):
    done = []
    for old, new in plan:
        if old != new:
            old.rename(new)
            done.append([str(old), str(new)])
    Path(log).write_text(json.dumps(done))
    return len(done)

def undo(log):
    for old, new in reversed(json.loads(Path(log).read_text())):
        Path(new).rename(old)

def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="Bulk file renamer (dry run by default)")
    ap.add_argument("folder"); ap.add_argument("--prefix", default="")
    ap.add_argument("--number", action="store_true"); ap.add_argument("--apply", action="store_true")
    ap.add_argument("--undo", action="store_true")
    a = ap.parse_args(argv)
    log = Path(a.folder) / ".rename_log.json"
    if a.undo:
        undo(log); print("undone"); return
    plan = make_plan(a.folder, a.prefix, a.number)
    show(plan)
    bad = find_problems(plan)
    if bad:
        print("STOPPED:", *bad, sep="\n  "); return
    if a.apply:
        print(apply(plan, log), "files renamed")
    else:
        print("dry run only. add --apply to rename")

if __name__ == "__main__":
    main()
