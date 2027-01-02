# Requirements traceability

The requirements traceability matrix (RTM) traces each requirement **forward**: where it came from, what builds it and what proves it. Use it with the [code traceability matrix](ctm.md), which traces the other way.

[![Traceability map: requirements and code](../diagrams/traceability-map.svg)](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/traceability-map.svg)

Spec for agents: [`traceability-map.yaml`](../diagrams/traceability-map.yaml).

**Related:** delivery sequence phases 2 (start it), then 4, 5 and 7 ([diagram](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/software-delivery-sequence.svg), [source](../diagrams/software-delivery-sequence.puml)) · [PRD](Standard_PRD_Template.md) · [requirements template](Requirements_Template.md) · [CTM](ctm.md) · [testing](testing.md) · [work tracking](work-tracking.md)

## How the files fit

| File | What it is | Who changes it |
|---|---|---|
| `docs/prd.md` | Your copy of the [PRD template](Standard_PRD_Template.md). It frames the product and goes stale | People, early on |
| `docs/req.md` | Requirements, from the [requirements template](Requirements_Template.md) | You |
| `docs/rtm.yaml` | The RTM: the living record of every requirement | The script adds records; you fill them in |
| `docs/rtm_register.html` | A page for reading the RTM | The script |

A script builds the RTM from `req.md`: on GitHub the [RTM workflow](github/build-register.yml), elsewhere the [local registers](local/registers.md). It never changes `req.md`, so the two do not need to be kept in step.

- A new requirement goes in `req.md`, or straight into the RTM with `add`.
- After a record exists, change it in the RTM only. Differences from `req.md`, deletions included, are reported, not applied.
- A requirement that is dropped stays, with status `Dropped`. Never reuse or renumber an ID.
- Without either script, keep `docs/rtm.yaml` by hand in the form below.

## Record

```yaml
version: 1
requirements:
  - id: "REQ-001"
    requirement: "The system SHALL export a report as CSV."
    acceptance: "The file opens in a spreadsheet"
    source: "ticket from the owner"
    design: ""       # design document, API operation or decision record
    work_item: ""    # work item ID
    code: ""         # module or path
    tests: ""        # test names or IDs
    status: "Proposed"
```

**Status:** `Proposed`, `Approved`, `In progress`, `Implemented`, `Verified`, `Dropped`. Only a person approves. `Verified` means its tests passed on the commit being released. Set it on `dev` once the full tests pass, and merge that change before `dev` goes into `main`; the full tests then run again on the new commit.

## Check before a release

- [ ] Every approved requirement in this release has code and at least one test, or a written reason why not
- [ ] Every requirement marked `Verified` has a passing result on the release commit
- [ ] Every requirement has a source
- [ ] Every approved requirement has an acceptance criterion
