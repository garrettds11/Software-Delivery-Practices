#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# A local issues register for projects without a tracker, with a check and an HTML page.
# Save as scripts/issues.py in YOUR project and run it from the project root:
#     python3 scripts/issues.py          creates the register if needed, checks it, writes the page
#     python3 scripts/issues.py --check  checks only and writes nothing (for hooks and CI)
#     python3 scripts/issues.py add ...  records a new issue   (add --help)
#     python3 scripts/issues.py set ...  changes one field     (set --help)
# Needs Python 3, PyYAML and the requirements register (build_register.py).
# Source: https://github.com/garrettds11/Software-Delivery-Practices
import argparse, html, json, pathlib, re, subprocess, sys

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is required: python3 -m pip install pyyaml")

# --- shared: keep this block identical in build_register.py and issues.py ---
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


def write_page(path, title, source, command, columns, records, problems=(), flagged=()):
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
        "FOOT": f"Generated from {html.escape(source)}. To change it, run {html.escape(command)} add or set, or edit that file.",
        "ROWS": "".join(lines),
    }
    page = PAGE
    for name, value in parts.items():  # ROWS goes last, so record text is never substituted
        page = page.replace(f"__{name}__", value)
    path.write_text(page, encoding="utf-8")


def append_record(text, name, record):
    """Add a record at the end of the list, keeping comments. The list must be the last key."""
    old = (yaml.safe_load(text) or {}).get(name) or []
    indent = re.search(r"^( *)- id:", text, re.M)
    pad = indent.group(1) if indent else "  "
    block = pad + "- " + f"\n{pad}  ".join(f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in record.items()) + "\n"
    new = re.sub(rf"^{name}:\s*\[\]\s*$", f"{name}:", text, flags=re.M).rstrip("\n") + "\n" + block
    if yaml.safe_load(new).get(name) != old + [record]:
        sys.exit(f"Could not add the record: keep '{name}:' as the last key, or edit the file by hand.")
    return new


def set_field(text, name, rid, field, value):
    """Change one field of one record, keeping everything else as written."""
    expected = yaml.safe_load(text)
    for record in expected.get(name) or []:
        if record.get("id") == rid:
            record[field] = value
    lines = text.splitlines()
    start = next((n for n, line in enumerate(lines)
                  if re.match(rf"\s*- id:\s*[\"']?{re.escape(rid)}[\"']?\s*$", line)), None)
    if start is None:
        sys.exit(f"Could not find {rid} (its 'id' must come first). Edit the file by hand.")
    depth = lines[start].index("-") + 2
    end = start + 1
    while end < len(lines) and (not lines[end].strip() or lines[end].startswith(" " * depth)):
        end += 1
    at = next((n for n in range(start + 1, end) if lines[n].startswith(" " * depth + field + ":")), None)
    new_line = " " * depth + f"{field}: {json.dumps(value, ensure_ascii=False)}"
    if at is None:
        lines.insert(start + 1, new_line)
    else:
        after = at + 1  # drop the rest of a value written over several lines
        while after < end and (lines[after].startswith(" " * (depth + 1)) or lines[after].startswith(" " * depth + "- ")):
            after += 1
        lines[at:after] = [new_line]
    new = "\n".join(lines) + "\n"
    if yaml.safe_load(new) != expected:
        sys.exit(f"Could not change {rid} safely. Edit the file by hand.")
    return new
# --- end shared ---

NEW = """# Issues register: the work items, for a project without an issue tracker.
# How to work:
#   1. Take one issue. Read it and the requirements it names in requirements.yaml.
#   2. No issue for the work? Add one: python3 scripts/issues.py add --help
#      No requirement for it? Ask the owner, then: python3 scripts/build_register.py add --help
#   3. python3 scripts/issues.py set ISS-001 status "In progress", then work on its branch.
#      Name the issue ID in every commit.
#   4. Write tests for the acceptance criteria, then record them:
#      python3 scripts/build_register.py set REQ-001 tests "test_name"
#   5. python3 scripts/issues.py set ISS-001 status Done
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
FIELDS = ["title", "type", "wanted", "done_when", "requirements", "group", "status", "branch"]


def load(path, name):
    try:
        entries = (yaml.safe_load(path.read_text(encoding="utf-8")) or {}).get(name) or []
        return [dict(e) for e in entries]
    except (OSError, yaml.YAMLError, AttributeError, TypeError, ValueError) as error:
        sys.exit(f"Could not read {path.as_posix()}: {error}")


def listed(value):
    return value if isinstance(value, list) else [value] if value else []


def find_problems(issues, requirements, path):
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
    return problems


def sync_work_items(issues, path):
    """Keep the work_item column of the requirements register in step with the issues."""
    if not path.exists():
        return False
    text, changed = path.read_text(encoding="utf-8"), False
    for entry in load(path, "requirements"):
        others = [p for p in str(entry.get("work_item") or "").split(", ") if p and not re.fullmatch(r"ISS-\d+", p)]
        mine = [str(i.get("id")) for i in issues
                if i.get("status") != "Dropped" and entry.get("id") in listed(i.get("requirements"))]
        value = ", ".join(others + mine)
        if value != str(entry.get("work_item") or ""):
            text, changed = set_field(text, "requirements", entry["id"], "work_item", value), True
    if changed:
        path.write_text(text, encoding="utf-8")
    return changed


def show(register, issues, problems):
    columns = [("ID", "id"), ("Title", "text"), ("Type", "short"), ("Status", "status"), ("Requirements", "short"),
               ("Wanted", "text"), ("Done when", "text"), ("Group", "short"), ("Branch", "short")]
    records = [[i.get("id"), i.get("title"), i.get("type"), i.get("status"),
                ", ".join(map(str, listed(i.get("requirements")))), i.get("wanted"),
                "; ".join(map(str, listed(i.get("done_when")))), i.get("group"), i.get("branch")] for i in issues]
    write_page(register.with_suffix(".html"), "Issues register", register.name, "python3 scripts/issues.py",
               columns, records, problems, {p.split(":")[0] for p in problems})


def main():
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--issues", default=argparse.SUPPRESS, help="default: docs/issues.yaml")
    common.add_argument("--requirements", default=argparse.SUPPRESS, help="default: docs/requirements.yaml")
    cli = argparse.ArgumentParser(description="Check, show and change the issues register.", parents=[common])
    cli.add_argument("--check", action="store_true", help="check only; write nothing")
    commands = cli.add_subparsers(dest="command")
    add = commands.add_parser("add", parents=[common], help="record a new issue")
    add.add_argument("--title", required=True, help="without the ID, which is added for you")
    add.add_argument("--type", required=True, help="such as feature or bug")
    add.add_argument("--req", action="append", required=True, help="requirement ID; repeat for more")
    add.add_argument("--done", action="append", required=True, help="a done-when line; repeat for more")
    for name in ("wanted", "group", "branch"):
        add.add_argument(f"--{name}", default="")
    change = commands.add_parser("set", parents=[common], help="change one field of one issue")
    change.add_argument("id", help="such as ISS-004")
    change.add_argument("field", choices=FIELDS)
    change.add_argument("value", help="for requirements, separate IDs with commas; for done_when, lines with ;")
    args = cli.parse_args()
    register = pathlib.Path(getattr(args, "issues", "docs/issues.yaml"))
    path = pathlib.Path(getattr(args, "requirements", "docs/requirements.yaml"))

    if not register.exists():
        if args.check:
            return 0
        register.parent.mkdir(parents=True, exist_ok=True)
        register.write_text(NEW, encoding="utf-8")
        print(f"Created {register.as_posix()}.")
    issues = load(register, "issues")
    requirements = {str(r.get("id")): r for r in load(path, "requirements")} if path.exists() else {}

    if args.command:
        text = register.read_text(encoding="utf-8")
        before = find_problems(issues, requirements, path)
        if args.command == "add":
            numbers = [int(str(i.get("id"))[4:]) for i in issues if re.fullmatch(r"ISS-\d+", str(i.get("id")))]
            iid = f"ISS-{max(numbers, default=0) + 1:03d}"
            record = {"id": iid, "title": f"{iid}: {args.title}", "type": args.type, "wanted": args.wanted,
                      "done_when": args.done, "requirements": args.req, "group": args.group,
                      "status": "Open", "branch": args.branch}
            text = append_record(text, "issues", record)
        else:
            iid, value = args.id, args.value
            if not any(i.get("id") == iid for i in issues):
                sys.exit(f"{iid} is not in the register.")
            if args.field in ("requirements", "done_when"):
                value = [v.strip() for v in value.split("," if args.field == "requirements" else ";") if v.strip()]
            if args.field == "title" and not value.startswith(f"{iid}: "):
                value = f"{iid}: {value}"
            text = set_field(text, "issues", iid, args.field, value)
        issues = [dict(i) for i in yaml.safe_load(text)["issues"]]
        new = [p for p in find_problems(issues, requirements, path) if p not in before and p.startswith(f"{iid}:")]
        if new:
            sys.exit("Nothing was written:\n" + "\n".join(new))
        register.write_text(text, encoding="utf-8")
        print(f"Added {iid}." if args.command == "add" else f"Set {args.field} of {iid}.")
        script = pathlib.Path(__file__).with_name("build_register.py")
        if sync_work_items(issues, path) and script.exists():
            subprocess.run([sys.executable, str(script), "view", "--register", str(path)], check=False)

    problems = find_problems(issues, requirements, path)
    if not args.check:
        show(register, issues, problems)
        print(f"View: {register.with_suffix('.html').as_posix()}")
    for problem in problems:
        print(problem)
    print(f"{len(issues)} issue(s), {len(problems)} problem(s).")
    return 1 if problems and not args.command else 0


sys.exit(main())
