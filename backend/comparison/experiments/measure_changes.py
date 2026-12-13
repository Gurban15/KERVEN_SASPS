"""Measures the 5 change requests (CR1-CR5) from the Git history.

For every change and variant it finds the commit "[CRn-A]" or "[CRn-B]" and
counts, only inside that variant's folder:
  - existing lines edited or deleted ("-" lines of git diff -U0)
  - lines added
  - files touched
  - existing functions changed: functions that already existed and got an
    edited, deleted or new line inside them, and their complexity before the
    change (how much working code had to be opened and re-tested)
It also measures both variants before CR1 and after each change (radon),
and lists the fix commits made after a change.

Run from backend/: python -m comparison.experiments.measure_changes
"""
import json
import os
import re
import subprocess

from radon.complexity import cc_visit
from radon.raw import analyze

BACKEND = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FOLDER = {"A": "backend/comparison/fara_sabloane", "B": "backend/comparison/cu_sabloane"}
CHANGES = {
    "CR1": "New discount (Black Friday)",
    "CR2": "New payment (instalments)",
    "CR3": "New notification (push)",
    "CR4": "Rule change (shipping limits)",
    "CR5": "Cross-cutting rule (KERVEN card free shipping)",
}
OUT = os.path.join(BACKEND, "comparison", "results", "changes.json")


def git(*args):
    return subprocess.run(["git", *args], cwd=os.path.dirname(BACKEND), check=True,
                          capture_output=True, text=True).stdout


def commit_for(tag):
    out = git("log", "--format=%H %s", "--fixed-strings", "--grep", "[%s]" % tag)
    for line in out.splitlines():
        sha, subject = line.split(" ", 1)
        if subject.startswith("[%s]" % tag):
            return sha
    raise SystemExit("commit [%s] not found" % tag)


def file_at(sha, path):
    try:
        return git("show", "%s:%s" % (sha, path))
    except subprocess.CalledProcessError:
        return ""


def _only_functions(code):
    # radon lists classes and also each method on its own; keep functions and methods
    return [b for b in cc_visit(code) if type(b).__name__ == "Function"]


def functions(code):
    # (name, first line, last line) of every function and method
    return [(b.fullname, b.lineno, b.endline) for b in _only_functions(code)]


def _cc_by_name(code):
    return {b.fullname: b.complexity for b in _only_functions(code)}


def diff_of(sha, folder):
    """Counts the changes of one commit inside one folder."""
    edited = added = 0
    files = set()
    touched = {}       # existing function -> its complexity before the change
    new_funcs = 0
    text = git("diff", "-U0", sha + "^", sha, "--", folder)
    current = None
    old_funcs, new_funcs_ranges, old_cc = [], [], {}
    for line in text.splitlines():
        if line.startswith(("+++ ", "--- ")):
            continue
        if line.startswith("diff --git"):
            current = line.split(" b/", 1)[1]
            files.add(current)
            old_code, new_code = file_at(sha + "^", current), file_at(sha, current)
            old_funcs, new_funcs_ranges = functions(old_code), functions(new_code)
            old_cc = _cc_by_name(old_code)
            new_funcs += len(set(_cc_by_name(new_code)) - set(old_cc))
            continue
        m = re.match(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", line)
        if m:
            o_start, o_count = int(m.group(1)), int(m.group(2) or 1) if m.group(2) != "0" else 0
            n_start, n_count = int(m.group(3)), int(m.group(4) or 1) if m.group(4) != "0" else 0
            # edited or deleted lines that were inside an existing function
            for ln in range(o_start, o_start + o_count):
                for name, a, b in old_funcs:
                    if a <= ln <= b:
                        touched[current + ":" + name] = old_cc[name]
            # new lines written inside a function that already existed
            for ln in range(n_start, n_start + n_count):
                for name, a, b in new_funcs_ranges:
                    if a <= ln <= b and name in old_cc:
                        touched[current + ":" + name] = old_cc[name]
            continue
        if line.startswith("-"):
            edited += 1
        elif line.startswith("+"):
            added += 1
    # a class and its method can both match; count the method only
    names = sorted(touched)
    return {
        "existing_lines_edited": edited,
        "lines_added": added,
        "files_touched": len(files),
        "existing_functions_changed": len(names),
        "complexity_of_changed_functions": sum(touched.values()),
        "functions_changed": names,
        "new_functions": new_funcs,
        "commit": sha[:7],
    }


def metrics_at(sha, folder):
    paths = [p for p in git("ls-tree", "-r", "--name-only", sha, "--", folder).splitlines()
             if p.endswith(".py") and not p.endswith("__init__.py")]
    cc, lloc, nfunc, maxcc = 0, 0, 0, 0
    for p in paths:
        code = file_at(sha, p)
        for f in _only_functions(code):
            cc += f.complexity
            nfunc += 1
            maxcc = max(maxcc, f.complexity)
        lloc += analyze(code).lloc
    return {"files": len(paths), "loc": lloc, "functions": nfunc,
            "cc_avg": round(cc / nfunc, 2) if nfunc else 0, "cc_max": maxcc}


def fixes():
    out = []
    for line in git("log", "--format=%h %s", "--fixed-strings", "--grep", "Fix after").splitlines():
        out.append(line)
    return out


def run():
    results = {"changes": {}, "growth": [], "fixes": fixes()}
    for cr, title in CHANGES.items():
        row = {"title": title}
        for v in ("A", "B"):
            row[v] = diff_of(commit_for("%s-%s" % (cr, v)), FOLDER[v])
        results["changes"][cr] = row

    base = commit_for("CR1-A") + "^"
    points = [("before", base)] + [(cr, commit_for(cr + "-B")) for cr in CHANGES]
    for label, sha in points:
        results["growth"].append({
            "after": label,
            "A": metrics_at(sha, FOLDER["A"]),
            "B": metrics_at(sha, FOLDER["B"]),
        })

    head = "{:<5}{:<44}{:>10}{:>10}{:>10}{:>10}".format(
        "", "Change", "edited A", "edited B", "added A", "added B")
    print(head)
    print("-" * len(head))
    for cr, row in results["changes"].items():
        print("{:<5}{:<44}{:>10}{:>10}{:>10}{:>10}".format(
            cr, row["title"], row["A"]["existing_lines_edited"], row["B"]["existing_lines_edited"],
            row["A"]["lines_added"], row["B"]["lines_added"]))
    print()
    print("Files touched / existing functions changed (their complexity before) / new functions:")
    for cr, row in results["changes"].items():
        a, b = row["A"], row["B"]
        print("  %s  A: %d files, %d func (cc %2d), %d new    B: %d files, %d func (cc %2d), %d new" % (
            cr, a["files_touched"], a["existing_functions_changed"], a["complexity_of_changed_functions"],
            a["new_functions"], b["files_touched"], b["existing_functions_changed"],
            b["complexity_of_changed_functions"], b["new_functions"]))
    print()
    print("Growth (largest function complexity, lines of code):")
    for g in results["growth"]:
        print("  after %-7s A: cc_max %2d, loc %3d    B: cc_max %2d, cc_avg %.2f, loc %3d" % (
            g["after"], g["A"]["cc_max"], g["A"]["loc"], g["B"]["cc_max"], g["B"]["cc_avg"], g["B"]["loc"]))
    if results["fixes"]:
        print()
        print("Fix commits after a change:")
        for f in results["fixes"]:
            print("  " + f)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(results, fh, ensure_ascii=False, indent=2)
    print("\nSaved: comparison/results/changes.json")
    return results


if __name__ == "__main__":
    run()
