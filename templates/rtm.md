# Requirements Traceability Matrix (RTM) template

Traces each requirement **forward**: where it came from, what builds it and what proves it. Use it with the [code traceability matrix](ctm.md), which traces the other way.

[![Traceability map: requirements and code](../diagrams/traceability-map.svg)](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/traceability-map.svg)

Spec for agents: [`traceability-map.yaml`](../diagrams/traceability-map.yaml).

**Related:** delivery sequence phases 2 (start it), then 4, 5 and 7 ([diagram](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/software-delivery-sequence.svg), [source](../diagrams/software-delivery-sequence.puml)) · [PRD](prd.md) · [CTM](ctm.md) · [testing](testing.md) · [work tracking](work-tracking.md)

## How to use it

- Give every "The system SHALL…" statement in PRD section 6 an ID: `REQ-001`, `REQ-002`, and so on. Never reuse or renumber an ID.
- Each requirement has an [acceptance criterion in the PRD](prd.md). The Tests column names the tests that check it.
- Add the row when the requirement is written. Fill the other columns as the work happens, in the same change.
- A requirement that is dropped stays, with status `Dropped` and the reason.

## Matrix

| ID | Requirement | Source | Design | Work item | Code | Tests | Status |
|---|---|---|---|---|---|---|---|
| REQ-{{NNN}} | The system SHALL {{behavior}} | {{PRD section, ticket or person}} | {{design doc, API operation or architecture decision record}} | {{work item ID}} | {{module or path}} | {{test names or IDs}} | {{status}} |

**Status:** `Proposed`, `Approved`, `In progress`, `Implemented`, `Verified`, `Dropped`. `Verified` means its tests passed on the commit being released.

## Check before a release

- [ ] Every approved requirement in this release has code and at least one test, or a written reason why not
- [ ] Every requirement marked `Verified` has a passing result on the release commit
- [ ] Every requirement has a source
- [ ] Every approved requirement has an acceptance criterion
