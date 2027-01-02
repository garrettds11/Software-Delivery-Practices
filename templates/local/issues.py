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


# --- page: keep this block identical in build_register.py and issues.py ---
PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
* { box-sizing: border-box; }
body { margin: 0; height: 100vh; display: flex; flex-direction: column;
       font: 13px/1.4 system-ui, -apple-system, "Segoe UI", sans-serif; color: #1f2328; }
header { display: flex; flex-wrap: wrap; align-items: baseline; gap: 4px 16px;
         padding: 8px 12px; border-top: 3px solid #2f3e4e; }
h1 { margin: 0; font-size: 16px; }
header span, footer { color: #636c76; }
.bar { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; padding: 0 12px 8px; }
input, select { font: inherit; padding: 3px 8px; border: 1px solid #c4cad1; border-radius: 3px; background: #fff; }
input { width: 22rem; max-width: 100%; }
.problems { margin: 0 12px 8px; padding: 4px 10px 4px 28px; max-height: 20vh; overflow: auto;
            border: 1px solid #d9dde1; border-left: 3px solid #b42318; }
.grid { flex: 1; overflow: auto; border-top: 1px solid #c4cad1; }
table { width: 100%; border-collapse: collapse; }
th, td { border: 1px solid #dfe3e7; padding: 3px 8px; text-align: left; vertical-align: top; }
th { position: sticky; top: 0; background: #edeff2; border-top: 0; white-space: nowrap;
     cursor: pointer; user-select: none; box-shadow: 0 1px 0 #c4cad1; }
th[aria-sort=ascending]::after { content: " \\25B2"; font-size: 9px; }
th[aria-sort=descending]::after { content: " \\25BC"; font-size: 9px; }
tbody tr:nth-child(even) { background: #f8f9fa; }
tbody tr:hover { background: #eef4fb; }
.id { font-family: ui-monospace, Consolas, monospace; white-space: nowrap; }
.text { min-width: 16rem; }
.short { overflow-wrap: break-word; }
.status { white-space: nowrap; }
.status::before { content: ""; display: inline-block; width: 7px; height: 7px; margin-right: 5px;
                  border-radius: 50%; background: #9aa4ae; }
.in-progress::before { background: #b7791f; }
.approved::before, .open::before { background: #2563a8; }
.implemented::before, .verified::before, .done::before { background: #2e7d4f; }
.empty { color: #a8b0b8; }
tr.flag td:first-child { box-shadow: inset 3px 0 0 #b42318; }
footer { padding: 4px 12px; border-top: 1px solid #c4cad1; font-size: 12px; }
@media print { body { height: auto; display: block; } .bar { display: none; } .grid { overflow: visible; }
               th { position: static; } @page { size: landscape; } }
</style>
</head>
<body>
<header><h1>__TITLE__</h1><span>__NOTE__</span></header>
<div class="bar">
<input id="find" type="search" placeholder="Search all columns" aria-label="Search all columns">
<select id="only" aria-label="Status"><option value="">All statuses</option>__OPTIONS__</select>
<span id="count"></span>
</div>
__PROBLEMS__<div class="grid">
<table>
<thead><tr>__HEAD__</tr></thead>
<tbody>
__ROWS__</tbody>
</table>
</div>
<footer>__FOOT__</footer>
<script>
const body = document.querySelector("tbody"), rows = [...body.rows];
const find = document.getElementById("find"), only = document.getElementById("only");
function filter() {
  const words = find.value.toLowerCase();
  let shown = 0;
  for (const row of rows) {
    row.hidden = !(row.textContent.toLowerCase().includes(words) && (!only.value || row.dataset.status === only.value));
    if (!row.hidden) shown++;
  }
  document.getElementById("count").textContent = shown + " of " + rows.length + " records";
}
find.addEventListener("input", filter);
only.addEventListener("change", filter);
document.querySelectorAll("th").forEach((th, column) => th.addEventListener("click", () => {
  const down = th.getAttribute("aria-sort") === "ascending";
  document.querySelectorAll("th").forEach(other => other.removeAttribute("aria-sort"));
  th.setAttribute("aria-sort", down ? "descending" : "ascending");
  rows.sort((a, b) => a.cells[column].textContent.localeCompare(b.cells[column].textContent, undefined, {numeric: true}) * (down ? -1 : 1));
  body.append(...rows);
}));
filter();
</script>
</body>
</html>
"""


def write_page(path, title, source, columns, records, problems=(), flagged=()):
    """A read-only page for people. columns are (heading, class); records are lists of values."""
    statuses, lines = [], []
    for record in records:
        cells, state = [], ""
        for (heading, kind), value in zip(columns, record):
            text = html.escape(str(value)) if value else '<span class="empty">&ndash;</span>'
            if kind == "status" and value:
                state = str(value)
                kind = "status " + html.escape(state.lower().replace(" ", "-"))
                if state not in statuses:
                    statuses.append(state)
            cells.append(f'<td class="{kind}">{text}</td>')
        flag = ' class="flag"' if str(record[0]) in flagged else ""
        lines.append(f'<tr data-status="{html.escape(state)}"{flag}>' + "".join(cells) + "</tr>\n")
    items = "".join(f"<li>{html.escape(p)}</li>" for p in problems)
    parts = {
        "TITLE": title,
        "NOTE": f"{len(records)} record(s)" + (f", {len(problems)} problem(s)" if problems else ""),
        "OPTIONS": "".join(f"<option>{html.escape(s)}</option>" for s in statuses),
        "PROBLEMS": f'<ul class="problems">{items}</ul>\n' if items else "",
        "HEAD": "".join(f"<th>{heading}</th>" for heading, _ in columns),
        "FOOT": f"Generated from {html.escape(source)}. Edit that file, not this page.",
        "ROWS": "".join(lines),
    }
    page = PAGE
    for name, value in parts.items():  # ROWS goes last, so record text is never substituted
        page = page.replace(f"__{name}__", value)
    path.write_text(page, encoding="utf-8")
# --- end page ---


if not args.check:
    view = register.with_suffix(".html")
    columns = [("ID", "id"), ("Title", "text"), ("Type", "short"), ("Status", "status"), ("Requirements", "short"),
               ("Wanted", "text"), ("Done when", "text"), ("Group", "short"), ("Branch", "short")]
    records = [[i.get("id"), i.get("title"), i.get("type"), i.get("status"),
                ", ".join(map(str, listed(i.get("requirements")))), i.get("wanted"),
                "; ".join(map(str, listed(i.get("done_when")))), i.get("group"), i.get("branch")] for i in issues]
    write_page(view, "Issues register", register.name, columns, records, problems,
               {p.split(":")[0] for p in problems})
    print(f"View: {view.as_posix()}")
for problem in problems:
    print(problem)
print(f"{len(issues)} issue(s), {len(problems)} problem(s).")
sys.exit(1 if problems else 0)
