# Spec-driven development

Spec-driven development (SDD) means writing down what the software must do first, then designing, building and testing against that. The specification is kept current as the code changes, and both people and agents work from it.

SDD is also a common abbreviation for *software design document*. In these pages it means spec-driven development.

## The documents

| Document | Answers |
|---|---|
| [Product requirements (PRD)](prd.md) | What is being built, for whom, and what it must do |
| [Requirements traceability (RTM)](rtm.md) | Which design, code and tests satisfy each requirement |
| [Code traceability (CTM)](ctm.md) | Why each part of the code exists |
| [API design](api.md) and [data flow](data-flow.md) | How the parts connect and what data moves |

A **software requirements specification (SRS)** is the precise list of requirements. For a small project it does not need to be a separate document: section 6 of the PRD does that job.

In a project, a YAML **requirements register** can hold the official list for scripts and agents to read. It has the same columns as the RTM. On GitHub, the [register workflow](github/build-register.yml) builds it from the PRD. Elsewhere, the [local registers](local/registers.md) do, and also record requirements that arrive after the PRD.

## The order

1. Write each requirement as "The system SHALL…" and give it an ID.
2. Give it an acceptance criterion that a test can check.
3. Design, then build.
4. Write the tests from the criteria, and record them in the RTM.
5. When behavior changes, change the requirement in the same change as the code.

## Further reading

[ISO/IEC/IEEE 29148:2018](https://www.iso.org/standard/72089.html) is the international standard for requirements engineering. It replaced IEEE 830, and the full text is sold by ISO and IEEE. These templates are deliberately lighter and do not claim to conform to it.
