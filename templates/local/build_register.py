#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Builds the requirements traceability matrix (RTM) as YAML from your requirements
# file, and an HTML page to read it. For local repositories, other git hosts and offline work.
# Save as scripts/build_register.py in YOUR project and run it from the project root:
#     python3 scripts/build_register.py
# Needs Python 3 and PyYAML. Runs offline and works with any git host, or none.
# It reads docs/req.md and writes docs/rtm.yaml. It never reads your PRD and never
# changes req.md. Run it again to add new requirements: existing records are not
# rewritten, and differences from req.md, deletions included, are reported. "add" records a requirement
# straight into the RTM and "set" changes one field. Run "add --help" or "set --help".
# Source: https://github.com/garrettds11/Software-Delivery-Practices
import argparse, html, json, pathlib, re, sys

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

STATUSES = ("Proposed", "Approved", "In progress", "Implemented", "Verified", "Dropped")

def page_of(register):
    return register.with_name("rtm_register.html")


def show(register, rows):
    """The HTML page for people."""
    columns = [("ID", "id"), ("Requirement", "text"), ("Acceptance criterion", "text"), ("Source", "short"),
               ("Design", "short"), ("Work item", "short"), ("Code", "short"), ("Tests", "short"), ("Status", "status")]
    keys = ("id", "requirement", "acceptance", "source", "design", "work_item", "code", "tests", "status")
    write_page(page_of(register), "Requirements traceability matrix", register.name,
               "python3 scripts/build_register.py", columns, [[e.get(k) for k in keys] for e in rows])


HEADER = ("# Requirements traceability matrix (RTM): the living record of the requirements.\n"
          "# Fill design, work_item, code and tests as the work happens.\n"
          "# New or changed: python3 scripts/build_register.py add | set   (--help lists the options)\n"
          "# Without the script, edit this file by hand. Never reuse or renumber an ID.\n"
          "# status: Proposed, Approved, In progress, Implemented, Verified, Dropped\n"
          "version: 1\nrequirements:\n")


def read_requirements(path):
    """The "## REQ-001" blocks of a requirements file, and notes about what was skipped."""
    found, notes, current, field, fenced = [], [], None, None, False
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
        elif fenced:
            continue
        elif line.startswith("#"):
            current = field = None
            m = re.match(r"##\s+\**(REQ-\d+)\b", line)
            if m:
                current = {"id": m.group(1), "requirement": "", "acceptance": "", "source": ""}
                found.append(current)
            elif re.match(r"(?i)#+\s*\**REQ\b", line):
                notes.append(f'Skipped "{line.strip()}": write the heading as "## REQ-001".')
        elif current:
            m = re.match(r"(?i)\s*[-*+]\s+\**(requirement|acceptance(?: criterion)?|source)\**\s*:\**\s*(.*)", line)
            if m:
                field = m.group(1).split()[0].lower()
                current[field] = m.group(2).strip()
            elif field and line.startswith((" ", "\t")) and line.strip():
                current[field] = f"{current[field]} {line.strip()}".strip()
            else:
                field = None
    ids = [e["id"] for e in found]
    twice = sorted({i for i in ids if ids.count(i) > 1})
    if twice:
        sys.exit(f"{path.as_posix()} uses an ID twice: {', '.join(twice)}. Nothing was written.")
    real = []
    for e in found:
        if "{{" in e["requirement"]:
            continue  # the example from the template
        for name in ("acceptance", "source"):
            if "{{" in e[name]:
                e[name] = ""
        if not e["requirement"]:
            notes.append(f'{e["id"]}: no "- Requirement:" line. Skipped.')
            continue
        if not re.search(r"\bSHALL\b", e["requirement"]):
            notes.append(f'{e["id"]}: not written as "The system SHALL ...".')
        real.append(e)
    if not real:
        notes.append(f"{path.as_posix()} has no requirements yet. Replace the {{{{...}}}} placeholders.")
    return real, notes


# --- commands ---
def key(s):
    return " ".join(s.lower().replace("*", "").rstrip(".").split())


def command(name):
    cli = argparse.ArgumentParser(prog=f"build_register.py {name}")
    cli.add_argument("--register", default="docs/rtm.yaml", help="default: %(default)s")
    if name == "add":
        cli.add_argument("--requirement", required=True, help='"The system SHALL ..."')
        cli.add_argument("--acceptance", required=True, help="a result that a test can check")
        cli.add_argument("--source", required=True, help="ticket or person")
        cli.add_argument("--from", dest="req", default="docs/req.md", help="requirements file, read so its IDs are not reused")
    if name == "set":
        cli.add_argument("id", help="such as REQ-002")
        cli.add_argument("field", choices=["requirement", "acceptance", "source", "design",
                                           "work_item", "code", "tests", "status"])
        cli.add_argument("value")
    a = cli.parse_args(sys.argv[2:])
    register = pathlib.Path(a.register)
    if not register.exists() and name != "add":
        sys.exit(f"No RTM at {register.as_posix()}. Run build_register.py first.")
    text = register.read_text(encoding="utf-8") if register.exists() else HEADER
    entries = (yaml.safe_load(text) or {}).get("requirements") or []
    if name == "view":
        show(register, entries)
        return

    if name == "add":
        requirement, acceptance, source = (" ".join(v.split()) for v in (a.requirement, a.acceptance, a.source))
        if not re.search(r"\bSHALL\b", requirement) or "{{" in requirement or not acceptance or not source:
            sys.exit('Write the requirement as "The system SHALL ...", with an acceptance criterion and a source.')
        written = read_requirements(pathlib.Path(a.req))[0] if pathlib.Path(a.req).is_file() else []
        known = entries + written
        if key(requirement) in {key(str(e.get("requirement", ""))) for e in known}:
            sys.exit(f"That requirement is already in the RTM or in {a.req}.")
        numbers = [int(e["id"][4:]) for e in known if re.fullmatch(r"REQ-\d+", str(e.get("id")))]
        rid = f"REQ-{max(numbers, default=0) + 1:03d}"
        record = {"id": rid, "requirement": requirement, "acceptance": acceptance, "source": source,
                  "design": "", "work_item": "", "code": "", "tests": "", "status": "Proposed"}
        text = append_record(text, "requirements", record)
        done = f"Added {rid} as Proposed."
    else:
        rid, field, value = a.id, a.field, " ".join(a.value.split())
        entry = next((e for e in entries if e.get("id") == rid), None)
        if entry is None:
            sys.exit(f"{rid} is not in the RTM.")
        if field == "status" and value not in STATUSES:
            sys.exit("Status must be one of: " + ", ".join(STATUSES))
        after = dict(entry, **{field: value})
        if after.get("status") == "Verified" and not after.get("tests"):
            sys.exit("Name the tests before marking it Verified.")
        if after.get("status") == "Approved" and not after.get("acceptance"):
            sys.exit("Write the acceptance criterion before approving it.")
        done = f"Set {field} of {rid}."
        text = set_field(text, "requirements", rid, field, value)
        if field in ("requirement", "acceptance"):
            if not value or (field == "requirement" and not re.search(r"\bSHALL\b", value)):
                sys.exit('Give a value; a requirement reads "The system SHALL ...".')
            text = set_field(text, "requirements", rid, "status", "Proposed")
            done += " It is Proposed again until approved."

    register.parent.mkdir(parents=True, exist_ok=True)
    register.write_text(text, encoding="utf-8")
    show(register, yaml.safe_load(text)["requirements"])
    print(done)


if sys.argv[1:2] and sys.argv[1] in ("add", "set", "view"):
    command(sys.argv[1])
    sys.exit(0)
# --- end commands ---

args = argparse.ArgumentParser(description="Build the RTM and an HTML view from a requirements file.")
args.add_argument("source", nargs="?", help="requirements file. Default: docs/req.md, then req.md")
args.add_argument("--register", default="docs/rtm.yaml", help="the RTM (default: %(default)s)")
args.add_argument("--no-view", action="store_true", help="do not write the HTML page")
args.add_argument("--summary", help="also write the summary to this file")
args = args.parse_args()
register = pathlib.Path(args.register)

source = pathlib.Path(args.source or ("docs/req.md" if pathlib.Path("docs/req.md").is_file() else "req.md"))
if source.is_file():
    found, notes = read_requirements(source)
elif args.source:
    sys.exit(f"No such file: {source.as_posix()}")
else:
    found, notes = [], ["No docs/req.md was found. Copy Requirements_Template.md to it and fill it in."]

exists = register.exists()
text = register.read_text(encoding="utf-8") if exists else HEADER
entries = (yaml.safe_load(text) or {}).get("requirements") or []
by_id = {e["id"]: e for e in entries}

new = []
for item in found:
    old = by_id.get(item["id"])
    if old:
        differs = [f for f in ("requirement", "acceptance") if item[f] and item[f] != old.get(f)]
        if differs:
            notes.append(f'{item["id"]}: {source.as_posix()} differs from the RTM ({", ".join(differs)}). '
                         "The RTM was not changed; make the change there.")
        continue
    entry = {**item, "source": item["source"] or source.as_posix(),
             "design": "", "work_item": "", "code": "", "tests": "", "status": "Proposed"}
    text = append_record(text, "requirements", entry)
    new.append(entry)

if source.is_file():
    listed = set(re.findall(r"(?m)^##\s+\**(REQ-\d+)\b", source.read_text(encoding="utf-8-sig")))
    gone = [e["id"] for e in entries if e["id"] not in listed and e.get("status") != "Dropped"]
    if gone:
        notes.append(f"In the RTM but not in {source.as_posix()}: {', '.join(gone)}. "
                     "If a requirement was deleted, mark its record Dropped.")

missing = [e["id"] for e in entries + new if not e.get("acceptance")]
if missing:
    notes.append("No acceptance criterion: " + ", ".join(missing))
untested = [e["id"] for e in entries if e.get("status") == "Verified" and not e.get("tests")]
if untested:
    notes.append("Verified but no tests named: " + ", ".join(untested))

if new:
    register.parent.mkdir(parents=True, exist_ok=True)
    register.write_text(text, encoding="utf-8")

view = page_of(register)
written = register.exists()
if written and not args.no_view:
    show(register, entries + new)

summary = [f"{len(new)} requirement(s) added to {register.as_posix()}."] + [f"- {n}" for n in notes]
if args.summary:
    pathlib.Path(args.summary).write_text("\n".join(summary) + "\n", encoding="utf-8")
print("\n".join(summary))
if written and not args.no_view:
    print(f"View: {view.as_posix()}")
