# Spec-driven development

Spec-driven development (SDD) means writing down what the software must do first, then designing, building and testing against that. The specification is kept current as the code changes, and both people and agents work from it.

SDD is also a common abbreviation for *software design document*. In these pages it means spec-driven development.

## The documents

| Document | Answers |
|---|---|
| [Product requirements (PRD)](Standard_PRD_Template.md) | What is being built and for whom |
| [Requirements](Requirements_Template.md) (`req.md`) | What it must do, and how a test can tell |
| [Requirements traceability (RTM)](requirements_traceability.md) | Which design, code and tests satisfy each requirement |
| [Code traceability (CTM)](ctm.md) | Why each part of the code exists |
| [API design](api.md) and [data flow](data-flow.md) | How the parts connect and what data moves |

A **software requirements specification (SRS)** is the precise list of requirements. For a small project `req.md` does that job.

The **RTM** is the living record built from `req.md`. It outlasts both the PRD and `req.md`.

## The order

1. Write each requirement as "The system SHALL…" and give it an ID.
2. Give it an acceptance criterion that a test can check.
3. Design, then build.
4. Write the tests from the criteria, and record them in the RTM.
5. When behavior changes, change the requirement in the same change as the code.

## Further reading

[ISO/IEC/IEEE 29148:2018](https://www.iso.org/standard/72089.html) is the international standard for requirements engineering. It replaced IEEE 830, and the full text is sold by ISO and IEEE. These templates are deliberately lighter and do not claim to conform to it.
