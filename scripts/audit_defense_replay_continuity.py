"""Compare complete tracked research trees; not a runtime replay."""
import argparse
import ast
import warnings
import json
import subprocess

PREFIXES = ("components/", "src/", "scripts/", "tests/")
PINNED = ("requirements-integration.txt", "pyproject.toml",
          "scripts/run_healthcar_final.py", "scripts/run_final_revision_attested.py",
          "components/research_packages.json")

def git(*args):
    return subprocess.check_output(["git", *args])

def tree(ref):
    entries = {}
    for entry in git("ls-tree", "-r", "-z", ref).split(b"\0"):
        if not entry:
            continue
        meta, path = entry.split(b"\t", 1)
        path = path.decode("utf-8")
        if path.startswith(PREFIXES) or path in PINNED:
            entries[path] = meta.decode("ascii")
    return entries

def compare(before, after):
    removed = sorted(before.keys() - after.keys())
    changed = sorted(p for p in before.keys() & after.keys() if before[p] != after[p])
    added = sorted(after.keys() - before.keys())
    return removed, changed, added

REPLAY_BASE = "019371a20334cf7002538e512636087ae7b00da8"
REVIEWED_PATH = "src/healthcar/runtime_inventory.py"
REVIEWED_OLD = "249fce72706437ca9d43c3fa6e5b950f31a2021d"
REVIEWED_NEW = "20742a1500a0a27861a69187fa50fbbe85ed083d"

def reviewed_escape_change(base, before, after, removed, changed):
    """Only recognize the exact reviewed blob pair; no path-wide exemption."""
    if base != REPLAY_BASE or removed or changed != [REVIEWED_PATH]:
        return False
    old_meta = before[REVIEWED_PATH].split()
    new_meta = after[REVIEWED_PATH].split()
    if old_meta[:2] != new_meta[:2] or old_meta[1] != "blob":
        return False
    if old_meta[2] != REVIEWED_OLD or new_meta[2] != REVIEWED_NEW:
        return False
    old = git("cat-file", "blob", REVIEWED_OLD).decode("utf-8")
    new = git("cat-file", "blob", REVIEWED_NEW).decode("utf-8")
    escape = chr(92) + chr(96)
    if old.count(escape) != 6 or new != old.replace(escape, chr(92) + escape):
        return False
    with warnings.catch_warnings(record=True):
        warnings.simplefilter("always")
        old_ast = ast.parse(old)
    with warnings.catch_warnings():
        warnings.simplefilter("error", SyntaxWarning)
        warnings.simplefilter("error", DeprecationWarning)
        new_ast = ast.parse(new)
    return ast.dump(old_ast, include_attributes=False) == ast.dump(new_ast, include_attributes=False)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--base", required=True)
    p.add_argument("--head", default="HEAD")
    p.add_argument("--reviewed-escape-fix", action="store_true",
                   help="Recognize only the exact reviewed escape-only blob pair; strict comparison remains the default.")
    args = p.parse_args()
    base = git("rev-parse", args.base).decode().strip()
    head = git("rev-parse", args.head).decode().strip()
    before, after = tree(base), tree(head)
    if not before or not after or not all(x in before for x in PINNED):
        raise SystemExit("Missing required research tree or pinned files")
    removed, changed, added = compare(before, after)
    strict = not removed and not changed
    reviewed = args.reviewed_escape_fix and reviewed_escape_change(base, before, after, removed, changed)
    report = {
        "status": "PASS_SCOPED" if strict else ("PASS_REVIEWED_CHANGE" if reviewed else "REVIEW_REQUIRED"),
        "strict_status": "PASS_SCOPED" if strict else "REVIEW_REQUIRED",
        "reviewed_change": REVIEWED_PATH if reviewed else None,
        "reviewed_change_evidence": "reports/defense_candidate_source_kit_replay_20261212.md" if reviewed else None,
        "base": base, "head": head, "baseline_entries": len(before),
        "retained_identical": len(before) - len(removed) - len(changed),
        "removed": removed, "changed": changed, "added": added,
        "pinned_matches": {x: before.get(x) == after.get(x) for x in PINNED},
        "new_replay": False, "scientific_acceptance": False,
        "scope": "Git tree entry equality; additions are enumerated, not validated; excludes product, demo, docs, workflow and untracked inputs"
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    if not (strict or reviewed):
        raise SystemExit(1)

if __name__ == "__main__":
    main()
