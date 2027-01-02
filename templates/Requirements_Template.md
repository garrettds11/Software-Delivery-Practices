# Requirements template

Copy this file into your project as `docs/req.md` and edit it: <a href="Requirements_Template.md" download>download the Markdown</a>. The [requirements traceability matrix](https://garrettds11.github.io/Software-Delivery-Practices/templates/requirements_traceability.html) is built from it. The [PRD template](https://garrettds11.github.io/Software-Delivery-Practices/templates/Standard_PRD_Template.html) guides the conversation that produces these.

- One block for each requirement. The heading is its ID: `## REQ-001`, `## REQ-002`. Never reuse or renumber an ID.
- **Requirement:** one behavior, written as "The system SHALL…".
- **Acceptance:** a result that a test can check.
- **Source:** the person, ticket or discussion that asked for it.

The block below is an example. Replace every `{{…}}`, then copy the block for the next one.

## REQ-001

- Requirement: The system SHALL {{behavior}}
- Acceptance: Given {{starting state}}, when {{action}}, then {{result}}
- Source: {{who asked, and when}}
