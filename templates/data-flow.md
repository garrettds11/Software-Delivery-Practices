# Data flow template

Shows what data moves where, for design. It needs no security background, and it is where a [threat model](threat-model.md) starts. In a project it belongs in the [product requirements document (PRD)](Standard_PRD_Template.md), section 8.2.

**Related:** delivery sequence phase 3, Design ([diagram](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/software-delivery-sequence.svg), [source](../diagrams/software-delivery-sequence.puml)) · [PRD](Standard_PRD_Template.md) · [threat model](threat-model.md) · [API design](api.md)

## How to draw one

1. List the **external entities**: people and systems you do not control.
2. List the **processes**: your parts that act on data.
3. List the **data stores**: where data rests.
4. Number each **flow** and name the data it carries. Data moves through a process: an external entity never reads or writes a store directly.
5. Draw a **trust boundary** around what you control.

Starter text, filled in for a password reset. Copy it and change the names:

```yaml
title: "Data flow: password reset"
boundaries:
  system: {label: Your system, contains: [web, db]}
nodes:
  user: {label: User, type: external}
  email: {label: Email service, type: external}
  web: {label: Web app, type: process}
  db: {label: Account database, type: store}
edges:
  - {id: F1, from: user, to: web, data: Email address}
  - {id: F2, from: web, to: db, data: Hash of reset token and expiry}
  - {id: F3, from: db, to: web, data: Account record}
  - {id: F4, from: web, to: email, data: Address and reset link}
  - {id: F5, from: email, to: user, data: Reset email}
  - {id: F6, from: user, to: web, data: Token and new password}
```

Start with one diagram of about ten elements or fewer. Give a complex process its own diagram instead of crowding the first one.

## Drawing tools

Any tool that draws boxes and arrows will do. Keep the flow table as the record, so changing tools loses nothing. Check current support and license before choosing. The last column says whether an AI agent or script can work with the tool without its graphical editor.

| Tool | Good for | Agent can drive it |
|---|---|---|
| [draw.io (diagrams.net)](https://www.drawio.com/docs/diagram-types/data-flow-diagrams/) | A free editor with a data flow shape library | Partly: edit the XML file; export needs the desktop app |
| [OWASP Threat Dragon](https://owasp.org/projects/threat-dragon) | Data flows you will threat model in the same tool | Partly: edit the JSON model; command line exports a PDF |
| Excalidraw | Quick, informal sketches | Partly: edit the JSON file; scripted export needs a third-party tool |
| Lucidchart, Miro, Visio | Teams that already use them | Not checked |

## Template

The tables are the record. A drawing is a picture of them.

**Scope:** {{feature or system}}

| Element | Type (external, process, store) | Inside the boundary? |
|---|---|---|
| {{name}} | {{type}} | {{yes / no}} |

| Flow | From | To | Data | Sensitivity (public, internal, personal, secret) | Protection |
|---|---|---|---|---|---|
| F1 | {{element}} | {{element}} | {{data}} | {{level}} | {{encryption, authentication}} |

## Worked examples

### Password reset

[![Data flow diagram: password reset](../diagrams/data-flow-password-reset.svg)](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/data-flow-password-reset.svg)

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

Spec: [`data-flow-password-reset.yaml`](../diagrams/data-flow-password-reset.yaml).

### Sign-in and sign-out

The web app checks the password, starts a session and ends it.

[![Data flow diagram: sign-in and sign-out](../diagrams/data-flow-sign-in.svg)](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/data-flow-sign-in.svg)

| Flow | From | To | Data | Sensitivity | Protection |
|---|---|---|---|---|---|
| F1 | User | Web app | Email and password | secret | HTTPS |
| F2 | Account database | Web app | Password hash | secret | Slow salted hash |
| F3 | Web app | Account database | Session hash | secret | Only a hash is stored |
| F4 | Web app | User | Session cookie | secret | HttpOnly, Secure, SameSite cookie |
| F5 | User | Web app | Sign-out request with cookie | secret | HTTPS, forgery protection |
| F6 | Web app | Account database | Delete session | internal | Only the app can write |

Spec: [`data-flow-sign-in.yaml`](../diagrams/data-flow-sign-in.yaml).

### MFA enrollment

A signed-in user adds an authenticator app. Multi-factor authentication (MFA) turns on only after a code checks out.

[![Data flow diagram: mfa enrollment](../diagrams/data-flow-mfa-enrollment.svg)](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/data-flow-mfa-enrollment.svg)

| Flow | From | To | Data | Sensitivity | Protection |
|---|---|---|---|---|---|
| F1 | User | Web app | Request to turn on MFA | internal | Password asked again |
| F2 | Web app | Account database | Pending secret | secret | Encrypted at rest |
| F3 | Web app | User | QR code with secret | secret | HTTPS, shown during setup only |
| F4 | User | Authenticator app | Scan QR code | secret | On the user's own screen |
| F5 | Authenticator app | User | One-time code | secret | Short-lived |
| F6 | User | Web app | One-time code | secret | HTTPS, limited attempts |
| F7 | Account database | Web app | Pending secret | secret | Only the app can read |
| F8 | Web app | Account database | Active, recovery hashes | secret | Recovery codes stored hashed |
| F9 | Web app | User | Recovery codes | secret | Shown once |

Spec: [`data-flow-mfa-enrollment.yaml`](../diagrams/data-flow-mfa-enrollment.yaml).
