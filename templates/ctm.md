# Code Traceability Matrix (CTM) template

Traces code **backward**: why each part exists and what tests it. It finds code that no requirement asks for, and shows what a change can affect. Use it with the [requirements traceability matrix](rtm.md).

## How to use it

- One row for each module, service or significant file. Do not list every function.
- Refer to requirements by their `REQ-NNN` IDs from the RTM.
- Update the row in the same change as the code.
- Where possible, put the ID in test names, commit messages or pull requests, so that a search can check the table.

## Matrix

| Code (path or component) | What it does | Requirements | Tests | Last change | Notes |
|---|---|---|---|---|---|
| `{{path}}` | {{one line}} | {{REQ-NNN, …}} | {{test files or IDs}} | {{commit or PR}} | {{}} |

Code that serves no single requirement (build scripts, shared helpers) is marked `Support`, with the reason in Notes.

## Check before a release

- [ ] Every changed part has a row
- [ ] Every row names a requirement or is marked `Support`
- [ ] Every path in the table still exists
- [ ] Code and requirements here agree with the RTM
