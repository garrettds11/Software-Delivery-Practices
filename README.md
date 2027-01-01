# garretts-swdev-bestpractices

Templates and process notes for starting and running a software project. They are starting points: copy what applies into the new project and fill it in.

AI agents: see [AGENTS.md](AGENTS.md) for how to apply this material to your project.

## Contents

| What | Use it to |
|---|---|
| [Software delivery sequence](https://garrettds11.github.io/garretts-swdev-bestpractices/diagrams/software-delivery-sequence.svg) ([PlantUML source](https://garrettds11.github.io/garretts-swdev-bestpractices/diagrams/software-delivery-sequence.puml)) | See who does what from request to operation |
| [Product requirements document](templates/prd.md) (PRD) ([HTML](https://garrettds11.github.io/garretts-swdev-bestpractices/templates/exports/prd.html), [PDF](https://garrettds11.github.io/garretts-swdev-bestpractices/templates/exports/prd.pdf)) | Describe what a product does today ("as-is") and what is out of scope |
| [Branch and CI policy template](templates/branch-and-ci-policy.md) | Decide the branch model, merge gates, test tiers, CI runners and rules for bots and AI agents |
| [Data flow template](templates/data-flow.md) | Show what data moves where, with three worked examples |
| [Threat model template](templates/threat-model.md) | Find what can go wrong in a design, and decide what to do |
| [Testing template](templates/testing.md) | Write unit tests and decide what to cover, with working examples |
| [Code security template](templates/code-security.md) | Choose security checks, merge blockers and fix times |
| [CI and tool examples](templates/ci-and-tool-examples.md) | Compare CI services and tools, with sample quick-check configurations |
| [Work tracking framework](templates/work-tracking.md) | Organize work items and groups in GitHub, Jira or another tracker |
| [Requirements traceability matrix](templates/rtm.md) (RTM) | Follow each requirement to its design, code, tests and status |
| [Code traceability matrix](templates/ctm.md) (CTM) | Follow each part of the code back to its requirements and tests |
| [ITSM intake example](https://garrettds11.github.io/garretts-swdev-bestpractices/diagrams/app-planning-process.svg) ([PlantUML source](https://garrettds11.github.io/garretts-swdev-bestpractices/diagrams/app-planning-process.puml)) | See a ticket-based intake, using a "Markdown File Library App" |

## Starting a new project

1. **Orient** with the [software delivery sequence](https://garrettds11.github.io/garretts-swdev-bestpractices/diagrams/software-delivery-sequence.svg). It shows the roles, human or agent, and every phase. If your organization takes in work through ITSM tickets, see the [ITSM intake example](https://garrettds11.github.io/garretts-swdev-bestpractices/diagrams/app-planning-process.svg) too.
2. **Record requirements** with the [PRD template](templates/prd.md). It is written for an existing build; for a new product, treat the "As-Is" sections as the intended v1.
3. **Set ground rules** with the [branch and CI policy template](templates/branch-and-ci-policy.md). Draft the project's agents file, CI setup and bot cycles from it, then leave the template out of the project. Add the test rules from the [testing template](templates/testing.md) and the checks from the [code security template](templates/code-security.md).
   Organize the backlog with the [work tracking framework](templates/work-tracking.md).
4. **Trace the work** with the [RTM](templates/rtm.md) and [CTM](templates/ctm.md). Start the RTM with the requirements and keep both current as code lands.

## How it fits together

[![Delivery pipeline](diagrams/delivery-pipeline.svg)](https://garrettds11.github.io/garretts-swdev-bestpractices/diagrams/delivery-pipeline.svg)

Build and Integrate follow `feature` → `dev` → `main`. Each issue gets its own branch, quick checks and a review guard `dev`, and the full test suite guards `main`.

[![Branch model](diagrams/1-branch-model.png)](https://garrettds11.github.io/garretts-swdev-bestpractices/diagrams/1-branch-model.png)

More diagrams: [traceability](https://garrettds11.github.io/garretts-swdev-bestpractices/diagrams/traceability-map.svg) · [security findings](https://garrettds11.github.io/garretts-swdev-bestpractices/diagrams/security-finding-lifecycle.svg) · [feature into dev](https://garrettds11.github.io/garretts-swdev-bestpractices/diagrams/2-feature-into-dev.png) · [dev into main](https://garrettds11.github.io/garretts-swdev-bestpractices/diagrams/3-dev-into-main.png) · [where tests run](https://garrettds11.github.io/garretts-swdev-bestpractices/diagrams/4-where-tests-run.png) · [urgent fix](https://garrettds11.github.io/garretts-swdev-bestpractices/diagrams/5-urgent-fix.png)

People can read the drawings; agents can read the text source beside each one (for example, [`delivery-pipeline.yaml`](diagrams/delivery-pipeline.yaml)) in `diagrams/` (PlantUML or YAML). Each template starts with a **Related** line that links its delivery phase and companion templates.

## Layout

```
templates/   PRD, branch/CI policy, data flow, threat model, testing, security, CI examples, RTM, CTM and work tracking
  exports/   HTML and PDF copies of the PRD template
diagrams/    all diagrams, with their PlantUML, YAML or pytm sources
```

## Editing

- `templates/prd.md` is the source for the PRD. The HTML and PDF copies do not update by themselves.
- Each drawing in `diagrams/` without a `.puml` source has a `.yaml` spec for machines. Change the drawing and its spec together.
- The pipeline, traceability and security SVG files are edited by hand. They repeat phases, rules and fix times from the delivery sequence and templates, so change them together.
- After editing a `.puml` file in `diagrams/`, render it again: `plantuml -tsvg diagrams/software-delivery-sequence.puml` or `plantuml -tsvg diagrams/app-planning-process.puml`.
