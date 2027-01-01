# Data flow template

Shows what data moves where, for design. It needs no security background, and it is where a [threat model](threat-model.md) starts. In a project it belongs in [PRD](prd.md) section 6.2.

## How to draw one

1. List the **external entities**: people and systems you do not control.
2. List the **processes**: your parts that act on data.
3. List the **data stores**: where data rests.
4. Number each **flow** and name the data it carries. Data moves through a process: an external entity never reads or writes a store directly.
5. Draw a **trust boundary** around what you control.

Start with one diagram of about ten elements or fewer. Give a complex process its own diagram instead of crowding the first one.

## Template

The tables are the record. A drawing is a picture of them.

**Scope:** {{feature or system}}

| Element | Type (external, process, store) | Inside the boundary? |
|---|---|---|
| {{name}} | {{type}} | {{yes / no}} |

| Flow | From | To | Data | Sensitivity (public, internal, personal, secret) | Protection |
|---|---|---|---|---|---|
| F1 | {{element}} | {{element}} | {{data}} | {{level}} | {{encryption, authentication}} |

## Worked example

[![Data flow diagram: password reset](../diagrams/data-flow-example.svg)](https://garrettds11.github.io/garretts-swdev-bestpractices/diagrams/data-flow-example.svg)

| Element | Type | Inside the boundary? |
|---|---|---|
| User | external | no |
| Email service | external | no |
| Web app | process | yes |
| Account database | store | yes |

| Flow | From | To | Data | Sensitivity | Protection |
|---|---|---|---|---|---|
| F1 | User | Web app | Email address | personal | HTTPS |
| F2 | Web app | Account database | Hash of reset token and expiry | secret | Only the app can write |
| F3 | Account database | Web app | Account record | personal | Only the app can read |
| F4 | Web app | Email service | Address and reset link | secret | TLS, API key |
| F5 | Email service | User | Reset email | secret | Link expires and works once |
| F6 | User | Web app | Token and new password | secret | HTTPS |

A spec of the drawing is in [`data-flow-example.yaml`](../diagrams/data-flow-example.yaml).
