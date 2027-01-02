# API design template

How to design, describe and check an HTTP API (application programming interface). The description is an [OpenAPI](https://spec.openapis.org/oas/v3.1.1.html) 3.1 file that people review and tools read.

**Related:** delivery sequence phase 3, Design ([diagram](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/software-delivery-sequence.svg), [source](../diagrams/software-delivery-sequence.puml)) · [PRD](Standard_PRD_Template.md) · [data flow](data-flow.md) · [threat model](threat-model.md) · [testing](testing.md) · [RTM](requirements_traceability.md)

## Start from the description

- Write or change `openapi.yaml` before the code, and review it in the same pull request.
- Copy the [starter file](https://garrettds11.github.io/Software-Delivery-Practices/templates/openapi-starter.yaml). It is a working example: replace its paths, schemas and values.
- Keep one file per API in the repository. It is the source of truth; generate reference pages and clients from it.
- OpenAPI 3.2 is newer and accepts 3.1 files. Move to it when every tool you use supports it.

## Design rules

| Topic | Default |
|---|---|
| **Paths** | Plural nouns, lower case with hyphens: `/orders/{orderId}`. The method is the verb |
| **Operation names** | Every operation has a unique `operationId`, such as `createOrder` |
| **Fields** | One naming style everywhere. Dates and times in RFC 3339, UTC |
| **Status codes** | 200, 201, 204 for success; 400, 401, 403, 404, 409, 422, 429 for caller errors; 5xx for server faults |
| **Errors** | [RFC 9457](https://www.rfc-editor.org/rfc/rfc9457) problem details, as `application/problem+json` |
| **Lists** | Paged, with a maximum page size. Prefer a cursor to page numbers |
| **Retries** | A request that creates or charges accepts an `Idempotency-Key` header |
| **Security** | Declare `security` for the whole API; an open operation says `security: []`. Check on every request that the caller may use that object |
| **Limits** | Set size and rate limits, and return 429 with `Retry-After` |
| **Versions** | Major version in the path (`/v1`). Only a breaking change gets a new one |

A change is **breaking** if a working caller can fail: removing or renaming anything, making an input required, narrowing what is accepted, or changing a type or meaning. Announce a removal, mark it `deprecated: true`, and keep it for {{notice period}}.

## Checks

| Check | When | Tool examples |
|---|---|---|
| The file is valid and follows your rules | Every pull request | [Redocly CLI](https://redocly.com/docs/cli), [Spectral](https://github.com/stoplightio/spectral) |
| No unannounced breaking change | Every pull request that changes the file | [oasdiff](https://github.com/oasdiff/oasdiff) |
| The running API matches the file | With the full tests | [Schemathesis](https://github.com/schemathesis/schemathesis) |
| Security review | Design, then each release | [OWASP API Security Top 10](https://owasp.org/API-Security/) |

Lint the file (needs Node.js):

```sh
npx @redocly/cli lint openapi.yaml
```

The starter passes with one warning, for its `example.com` server address. Replace the address with yours.

## Traceability

Put the `operationId` in the Design column of the [RTM](requirements_traceability.md), and name it in the tests that cover it.
