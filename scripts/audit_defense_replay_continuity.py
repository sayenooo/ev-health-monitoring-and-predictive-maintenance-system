"""Compare complete tracked research trees; not a runtime replay."""
import argparse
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

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--base", required=True)
    p.add_argument("--head", default="HEAD")
    args = p.parse_args()
    base = git("rev-parse", args.base).decode().strip()
    head = git("rev-parse", args.head).decode().strip()
    before, after = tree(base), tree(head)
    if not before or not after or not all(x in before for x in PINNED):
        raise SystemExit("Missing required research tree or pinned files")
    removed, changed, added = compare(before, after)
    report = {
        "status": "PASS_SCOPED" if not removed and not changed else "REVIEW_REQUIRED",
        "base": base, "head": head, "baseline_entries": len(before),
        "retained_identical": len(before) - len(removed) - len(changed),
        "removed": removed, "changed": changed, "added": added,
        "pinned_matches": {x: before.get(x) == after.get(x) for x in PINNED},
        "new_replay": False, "scientific_acceptance": False,
        "scope": "Git tree entry equality; additions are enumerated, not validated; excludes product, demo, docs, workflow and untracked inputs"
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    if removed or changed:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
