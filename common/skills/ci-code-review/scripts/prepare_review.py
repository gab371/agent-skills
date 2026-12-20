#!/usr/bin/env python3
"""Measure a review diff and snapshot it for the review agents.

Usage (from the repository under review):
  python3 prepare_review.py --base origin/develop --rev <SHA> --out .review/pr-175_round-1 [paths...]
  python3 prepare_review.py --base HEAD --rev WORKING_TREE --out .review/no-pr [paths...]

Writes into --out:
  stats.md                     diff size, moved-code ratio, effective lines (drives the tier)
  snapshot/<path>              each changed file at --rev (line numbers == the PR's)
  snapshot/<path>.diff         that file's diff vs the merge-base, 3 lines of context

A line counts as "moved" when the same non-trivial line (whitespace-insensitive) is deleted
somewhere in the diff and added somewhere else: extracted classes, split adapters,
re-ordered methods. Moved lines are excluded from the effective size.
"""
import argparse
import collections
import pathlib
import subprocess
import sys

SKIPPED_DIRS = (".agents/", ".claude/", ".cursor/", ".kilocode/", ".clinerules/", ".github/", ".review")
TRIVIAL = {"", "{", "}", "(", ")", ");", "};", "},", "})", "));", "*/", "/**", "*", "@Override", "else {", "} else {", "return;", "break;", "try {", "]", "];", "],", "});", "})"}
IMPORT_PREFIXES = ("import ", "from ", "using ", "#include ", "package ", "export {", "export *")
MOSTLY_MOVED = 0.6


def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def is_test(path):
    name = path.rsplit("/", 1)[-1]
    return (
        "/src/test/" in path or path.startswith("src/test/") or "/__tests__/" in path
        or "/tests/" in path or path.startswith("tests/") or "/test/" in path or path.startswith("test/")
        or ".test." in path or ".spec." in path
        or name.startswith("test_") or name.endswith(("_test.go", "_test.py", "Test.java", "Tests.java", "IT.java"))
    )


def normalize(line):
    return " ".join(line.split())


def significant(text):
    return text not in TRIVIAL and not text.startswith(IMPORT_PREFIXES) and len(text) > 3


def changed_lines(range_args, paths):
    """Return (added, deleted) normalized significant lines, plus raw +/- count."""
    out = git("diff", "-U0", "--no-color", "--no-ext-diff", *range_args, "--", *paths)
    added, deleted, raw = [], [], 0
    for line in out.splitlines():
        if line.startswith(("+++", "---")):
            continue
        if line.startswith("+") or line.startswith("-"):
            raw += 1
            text = normalize(line[1:])
            if significant(text):
                (added if line[0] == "+" else deleted).append(text)
    return added, deleted, raw


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", required=True)
    parser.add_argument("--rev", required=True, help="commit SHA, or WORKING_TREE")
    parser.add_argument("--out", required=True)
    parser.add_argument("paths", nargs="*")
    args = parser.parse_args()

    working_tree = args.rev == "WORKING_TREE"
    range_args = [args.base] if working_tree else [f"{args.base}...{args.rev}"]
    out_dir = pathlib.Path(args.out)

    files = []  # (status, paths-for-diff, path-at-rev)
    for row in git("diff", "--name-status", "-M", *range_args, "--", *args.paths).splitlines():
        parts = row.split("\t")
        status, paths = parts[0][0], parts[1:]
        current = paths[-1]
        if current.startswith(SKIPPED_DIRS):
            continue
        files.append((status, paths, current))
    if not files:
        sys.exit("No changed files.")

    per_file = {}
    all_added, all_deleted = collections.Counter(), collections.Counter()
    for status, paths, current in files:
        added, deleted, raw = changed_lines(range_args, paths)
        per_file[current] = (status, added, deleted, raw)
        all_added.update(added)
        all_deleted.update(deleted)

    # Moved = text both deleted and added somewhere in the diff; consume the budget file by file.
    budget_add = {t: min(n, all_deleted[t]) for t, n in all_added.items() if t in all_deleted}
    budget_del = dict(budget_add)

    rows, totals = [], collections.Counter()
    for path, (status, added, deleted, raw) in per_file.items():
        moved = 0
        for text in added:
            if budget_add.get(text, 0) > 0:
                budget_add[text] -= 1
                moved += 1
        for text in deleted:
            if budget_del.get(text, 0) > 0:
                budget_del[text] -= 1
                moved += 1
        substantive = len(added) + len(deleted)
        new = substantive - moved
        ratio = moved / substantive if substantive else 0.0
        test = is_test(path)
        weighted = new * (0.5 if test else 1)
        totals["raw"] += raw
        totals["moved"] += moved
        totals["effective"] += weighted
        totals["test" if test else "main"] += 1
        rows.append((path, status, raw, moved, new, ratio, test))

    out_dir.mkdir(parents=True, exist_ok=True)
    for path, status, *_ in rows:
        if status == "D":
            continue
        target = out_dir / "snapshot" / path
        target.parent.mkdir(parents=True, exist_ok=True)
        content = pathlib.Path(path).read_text() if working_tree else git("show", f"{args.rev}:{path}")
        target.write_text(content)
        paths = next(p for s, p, c in files if c == path)
        (target.parent / (target.name + ".diff")).write_text(
            git("diff", "-U3", "--no-color", "--no-ext-diff", *range_args, "--", *paths))

    moved_files = [r for r in rows if r[5] >= MOSTLY_MOVED and r[3] > 0]
    lines = [
        f"# Diff stats — {' '.join(range_args)}",
        "",
        f"- Files: {len(rows)} ({totals['main']} main / {totals['test']} test)",
        f"- Raw changed lines: {totals['raw']}",
        f"- Moved lines (deleted here, re-added there): {totals['moved']}",
        f"- **Effective lines: {round(totals['effective'])}** (new substantive lines; test lines count half; "
        f"blank lines, lone brackets and imports excluded) — use this for the tier",
        "",
        "## Mostly moved files (≥ 60% of substantive lines moved) — review as pre-existing code",
        *([f"- `{r[0]}` — {r[3]} moved / {r[4]} new" for r in moved_files] or ["- none"]),
        "",
        "## Per file",
        "| File | Status | Raw | Moved | New |",
        "|------|--------|-----|-------|-----|",
        *[f"| `{r[0]}` | {r[1]} | {r[2]} | {r[3]} | {r[4]} |" for r in sorted(rows, key=lambda r: -r[4])],
        "",
        f"Snapshots: `{out_dir}/snapshot/<path>` (file at the revision) and `<path>.diff` (its diff).",
    ]
    (out_dir / "stats.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
