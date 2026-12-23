"""Validate feature links and detect lost requirements and test cases across a PR."""
import argparse
import ast
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
TABLES = ("PROJECT_REQUIREMENTS", "FEATURE_INVENTORY", "TEST_MATRIX")


def catalog(read):
    tables = []
    for name in TABLES:
        rows = {}
        for line in read("docs/" + name + ".md").splitlines():
            cells = [s.strip() for s in line.strip().strip("|").split("|")]
            if not re.fullmatch(r"(REQ|FEAT)-\d+", cells[0]):
                continue
            if name == TABLES[0]:
                req, feat, status = cells[:3]
            elif name == TABLES[1]:
                feat, req, status = cells[0], cells[2], cells[7]
            else:
                feat, req = cells[:2]
                status = ""
            if not re.fullmatch(r"FEAT-\d{3,}", feat) or not re.fullmatch(r"REQ-\d{3,}", req):
                raise ValueError(f"{name}: invalid ID {feat} / {req}")
            if feat in rows or not cells[-1]:
                raise ValueError(f"{name}: duplicate feature or empty evidence for {feat}")
            rows[feat] = (req, status)
        if not rows:
            raise ValueError(f"No feature rows in {name}")
        tables.append(rows)
    requirements, features, tests = tables
    for table in (features, tests):
        for feat in requirements.keys() | table.keys():
            if requirements.get(feat, (None,))[0] != table.get(feat, (None,))[0]:
                raise ValueError(f"Inconsistent requirement or test mapping for {feat}")
    if len({r for r, _ in requirements.values()}) != len(requirements):
        raise ValueError("Duplicate requirement ID")
    return {f: (*v, features[f][1]) for f, v in requirements.items()}


def compare(old, new):
    for feat, (req, status, state) in old.items():
        if feat not in new or new[feat][0] != req:
            raise ValueError(f"Lost or reassigned {feat} / {req}")
        _, current, now = new[feat]
        if (status in ("VERIFIED", "DEPRECATED") and status != current or
                (status == "DEPRECATED") != (current == "DEPRECATED") or
                (state == "DEPRECATED") != (now == "DEPRECATED")):
            raise ValueError(f"Review lifecycle change for {feat} / {req}")


def cases(source):
    tree = ast.parse(source)
    names = set()
    for cls in [tree] + [n for n in tree.body if isinstance(n, ast.ClassDef)]:
        for fn in cls.body:
            if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)) and fn.name.startswith("test_"):
                names.add(getattr(cls, "name", "") + "." + fn.name)
    return names


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT).decode("utf-8-sig")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", help="Base commit of the change")
    base = parser.parse_args().base
    read = lambda path: (ROOT / path).read_text(encoding="utf-8-sig")
    current = catalog(read)
    for path in ("AGENTS.md", "docs/UPDATE_PLAN.md", "docs/UPDATE_PROMPT.md",
                 "docs/AUDIT_PROMPT.txt", ".github/pull_request_template.md"):
        if not read(path).strip():
            raise ValueError("Missing project memory " + path)
    print(f"{len(current)} linked features")
    if not base:
        print("Local checks only. No historical comparison.")
        return
    sha = git("rev-parse", "--verify", "--end-of-options", base + "^{commit}").strip()
    prior = lambda path: git("show", sha + ":" + path)
    compare(catalog(prior), current)
    if prior("docs/AUDIT_PROMPT.txt").splitlines() != read("docs/AUDIT_PROMPT.txt").splitlines():
        raise ValueError("Preserve the original audit prompt. Edit UPDATE_PROMPT.md instead.")
    count = 0
    for path in git("ls-tree", "-r", "--name-only", sha, "tests").splitlines():
        if not Path(path).match("test_*.py"):
            continue
        old = cases(prior(path))
        if old:
            missing = old - cases(read(path))
            if missing:
                raise ValueError(f"{path}: removed tests {sorted(missing)}")
            count += len(old)
    print(f"Compared {count} prior test definitions against {sha}. This is not a test run.")


if __name__ == "__main__":
    main()
