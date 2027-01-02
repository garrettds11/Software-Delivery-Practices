#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# A local issues register for projects without a tracker, with a check and an HTML page.
# Save as scripts/issues.py in YOUR project and run it from the project root:
#     python3 scripts/issues.py          creates the register if needed, checks it, writes the page
#     python3 scripts/issues.py --check  checks only and writes nothing (for hooks and CI)
# Needs Python 3, PyYAML and the requirements register (build_register.py).
# Source: https://github.com/garrettds11/Software-Delivery-Practices
import argparse, html, pathlib, re, sys

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is required: python3 -m pip install pyyaml")

args = argparse.ArgumentParser(description="Check the issues register and build a page to read it.")
args.add_argument("--issues", default="docs/issues.yaml", help="default: %(default)s")
args.add_argument("--requirements", default="docs/requirements.yaml", help="default: %(default)s")
args.add_argument("--check", action="store_true", help="check only; write nothing")
args = args.parse_args()
register = pathlib.Path(args.issues)

NEW = """# Issues register: the work items, for a project without an issue tracker.
# How to work:
#   1. Take one issue. Read it and the requirements it names in requirements.yaml.
#   2. No issue for the work? Add one first. No requirement for it? Ask the owner.
#   3. Set status to In progress and work on its branch. Name its ID in every commit.
#   4. Write tests for the acceptance criteria and name them in requirements.yaml.
#   5. Run python3 scripts/issues.py, then set status to Done.
# status: Open, In progress, Done, Dropped
#
# Example (copy it under "issues:" and remove the # marks):
#   - id: ISS-001
#     title: "ISS-001: Export report as CSV"
#     type: feature
#     wanted: Users need the report in a spreadsheet
#     done_when:
#       - The downloaded file opens in a spreadsheet
#     requirements: [REQ-002]
#     group: ""
#     status: Open
#     branch: feature/ISS-001-csv-export
version: 1
issues:
"""
STATUSES = ("Open", "In progress", "Done", "Dropped")

if not register.exists():
    if args.check:
        sys.exit(0)
    register.parent.mkdir(parents=True, exist_ok=True)
    register.write_text(NEW, encoding="utf-8")
    print(f"Created {register.as_posix()}.")


def load(path, name):
    try:
        entries = (yaml.safe_load(path.read_text(encoding="utf-8")) or {}).get(name) or []
        return [dict(e) for e in entries]
    except (OSError, yaml.YAMLError, AttributeError, TypeError, ValueError) as error:
        sys.exit(f"Could not read {path.as_posix()}: {error}")


def listed(value):
    return value if isinstance(value, list) else [value] if value else []


issues = load(register, "issues")
path = pathlib.Path(args.requirements)
requirements = {str(r.get("id")): r for r in load(path, "requirements")} if path.exists() else {}

problems, seen = [], set()
for issue in issues:
    iid = str(issue.get("id") or "")
    name = iid or "An issue with no ID"
    if not re.fullmatch(r"ISS-\d+", iid):
        problems.append(f"{name}: the ID must look like ISS-001.")
    if iid in seen:
        problems.append(f"{name}: the ID is used twice.")
    seen.add(iid)
    if not str(issue.get("title") or "").startswith(f"{iid}: "):
        problems.append(f"{name}: the title must start with its ID.")
    for field in ("type", "done_when"):
        if not issue.get(field):
            problems.append(f"{name}: {field} is empty.")
    status = issue.get("status")
    if status not in STATUSES:
        problems.append(f"{name}: status must be one of {', '.join(STATUSES)}.")
    wanted = listed(issue.get("requirements"))
    if not wanted and status != "Dropped":
        problems.append(f"{name}: names no requirement.")
    for rid in wanted:
        requirement = requirements.get(str(rid))
        if requirement is None:
            problems.append(f"{name}: {rid} is not in {path.as_posix()}.")
        elif status == "Done" and not requirement.get("tests"):
            problems.append(f"{name}: is Done, but {rid} names no tests.")


def write_view(view):
    """A read-only page for people. The YAML stays the official list."""
    rows = ""
    for issue in issues:
        cells = [issue.get("id"), issue.get("title"), issue.get("type"), issue.get("wanted"),
                 "; ".join(map(str, listed(issue.get("done_when")))),
                 ", ".join(map(str, listed(issue.get("requirements")))),
                 issue.get("group"), issue.get("status"), issue.get("branch")]
        rows += "<tr>" + "".join(f"<td>{html.escape(str(c or ''))}</td>" for c in cells) + "</tr>\n"
    found = "".join(f"<li>{html.escape(p)}</li>" for p in problems)
    view.write_text(f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Issues register</title>
<style>
body {{ font: 15px/1.5 system-ui, sans-serif; margin: 2rem; color: #222; }}
h1 {{ margin-bottom: 0; }}
p {{ color: #555; }}
ul {{ color: #b00020; }}
.wrap {{ overflow-x: auto; }}
table {{ border-collapse: collapse; width: 100%; min-width: 50rem; }}
th, td {{ border: 1px solid #ddd; padding: .5rem .7rem; text-align: left; vertical-align: top; }}
th {{ background: #f5f3ff; }}
td:first-child {{ white-space: nowrap; font-weight: 600; }}
</style>
</head>
<body>
<h1>Issues register</h1>
<p>{len(issues)} issue(s), {len(problems)} problem(s).
Generated from {html.escape(register.name)}; edit that file, not this page.</p>
<ul>{found}</ul>
<div class="wrap">
<table>
<thead><tr><th>ID</th><th>Title</th><th>Type</th><th>Wanted</th><th>Done when</th><th>Requirements</th><th>Group</th><th>Status</th><th>Branch</th></tr></thead>
<tbody>
{rows}</tbody>
</table>
</div>
</body>
</html>
""", encoding="utf-8")


if not args.check:
    view = register.with_suffix(".html")
    write_view(view)
    print(f"View: {view.as_posix()}")
for problem in problems:
    print(problem)
print(f"{len(issues)} issue(s), {len(problems)} problem(s).")
sys.exit(1 if problems else 0)
