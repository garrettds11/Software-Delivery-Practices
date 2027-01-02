# Application intake template

An optional worksheet for picking a starting stack before you write requirements. The answers feed the [product requirements document (PRD)](Standard_PRD_Template.md).

**Related:** delivery sequence phase 1, Intake ([diagram](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/software-delivery-sequence.svg), [source](../diagrams/software-delivery-sequence.puml)) · [PRD](Standard_PRD_Template.md) · [API design](api.md) · [data flow](data-flow.md) · [threat model](threat-model.md) · [branch and CI policy](branch-and-ci-policy.md)

## Use it for your project

- **Fill it in:** use the [intake tool](https://garrettds11.github.io/Software-Delivery-Practices/templates/intake-tool.html), then copy or download your answers.
- **Get your own copy:** <a href="intake.md" download>download the Markdown</a> into your project, or fork the repository. It is [CC0](../LICENSE-TEMPLATES): no credit needed.
- **Make it yours:** change the questions, answers, defaults and decision rules to fit your team. Keep existing IDs and give new questions new ones, so older answers still line up.
- **Rebuild the tool** after editing your copy in a fork: `python3 scripts/build_intake_tool.py`.

## Run it with an LLM

Give the assistant this page and say:

```text
Run the intake. Ask me one section at a time. Where a question has a default, state it and
let me keep or change it. Then apply the decision rules and write the results. Say which
rule led to each choice. Do not guess an answer; mark it open.
```

## 1. Users and product

| ID | Question | Answers | Default |
|---|---|---|---|
| IN-01 | Primary device? | mobile, desktop, both | |
| IN-02 | Will users install an app? | must install, prefer web, unsure (validate) | |
| IN-03 | Connectivity? | always online, intermittent, offline-first (works offline, syncs later) | |
| IN-04 | What kind of app? (all that apply) | real-time, forms and data entry, media-heavy, location-aware, secure data (health, money, personal), enterprise backend, other | |
| IN-05 | Who uses it? (all that apply) | consumers, businesses, internal team | |

## 2. Version 1 features

Mark what version 1 requires and give each a measurable target.

| ID | Feature | Required? | Example target |
|---|---|---|---|
| IN-06 | Sign-in | | 95% of sign-ins finish within 1 s, 99% succeed |
| IN-07 | User data storage | | Store and retrieve within 200 ms |
| IN-08 | Offline use | | Read-only offline, syncs within 30 s of reconnecting |
| IN-09 | Push notifications | | 95% delivered within 5 s |
| IN-10 | Payments | | Card data never touches our servers (PCI SAQ A) |
| IN-11 | Real-time sync | | Updates arrive within 250 ms |
| IN-12 | File uploads | | 95% of {{typical file size}} uploads finish within 10 s at 5 Mbps |

## 3. Delivery and budget

The defaults favor a fast first release. Change any of them, and record why.

| ID | Question | Answers | Default |
|---|---|---|---|
| IN-13 | Time to first release (minimum viable product, MVP)? | 2–4 days, 2–4 weeks, 1–3 months, 6+ months | 2–4 days |
| IN-14 | Rank the performance priorities | high throughput, fast cold start, fast UI | High throughput, then fast cold start, then fast UI |
| IN-15 | Budget for the MVP, after it, and at scale? | very low, moderate, invest | Very low, then moderate, then invest |

## 4. User experience

| ID | Question | Answers |
|---|---|---|
| IN-16 | Main goal? | simplicity, speed for power users, guidance, immersion, density |
| IN-17 | Where is it used? (all that apply) | one hand, two hands, tablet, desktop, TV or kiosk |
| IN-18 | Look? | minimal, bold, elegant, technical, brutalist, soft, or reference links |
| IN-19 | Complexity? | one main workflow, 2–3 modes, multi-tool workspace |
| IN-20 | Performance limits? (all that apply) | 60 fps animation, low-end phones, all screen sizes, full offline use |
| IN-21 | Accessibility? (all that apply) | WCAG AA (minimum), WCAG AAA, screen reader, high contrast, dyslexia-friendly type |
| IN-22 | Input? (all that apply) | tap, gestures, click, keyboard, voice |
| IN-23 | Platform look? | native components, identical everywhere, feels native, brand-first |

## 5. Team

| ID | Question | Answers | Default |
|---|---|---|---|
| IN-24 | Current skills? (all that apply) | JavaScript or TypeScript, Java or Kotlin, Swift, Go, Python, Rust, learning | Learning, with AI assistance |
| IN-25 | How to choose a language? | least friction to the MVP, best tool for each job, one language everywhere | Least friction, then best tool; one language only if it costs neither |

## 6. Non-functional needs

Answer each **yes**, **no** or **later**.

| ID | Need |
|---|---|
| IN-26 | Regulated or personal data. If yes, name the rules (HIPAA, PCI, GDPR, other) |
| IN-27 | Encryption of data stored on the device |
| IN-28 | Audit logs and analytics |
| IN-29 | Users in several regions |
| IN-30 | Long-term maintenance |
| IN-31 | Native apps in the future |

## Decision rules

These are starting suggestions. Where you depart from one, record the reason. Pick the client and the backend separately; in each table, use the first row that fits.

| Client: when | Suggest |
|---|---|
| IN-01 is mobile or both, and IN-03 is offline-first | React Native or Flutter with a local database |
| IN-02 is must install | React Native or Flutter; Swift or Kotlin if IN-23 needs native components |
| Anything else | Web app in TypeScript; make it installable (progressive web app, PWA) if IN-01 includes mobile |

| Backend: when IN-04 includes | Suggest | Frameworks | Build tool |
|---|---|---|---|
| enterprise backend | Java or Kotlin | Spring, Quarkus, Micronaut | Gradle |
| media-heavy | Go or Python, with queued workers | Gin or stdlib; FastAPI | go build; pip or Poetry |
| real-time | Node or Go, or a managed real-time service | Fastify, NestJS; Gin | pnpm or npm; go build |
| anything else | TypeScript on Node | Fastify, NestJS, Express, Next.js | pnpm or npm |

Rust (Actix or Rocket, built with cargo) is an option when the team already knows it.

**Infrastructure**

| Stage | Suggest |
|---|---|
| MVP | Serverless first, then managed services, then self-hosted. Managed databases. For example, on AWS: Lambda, S3, DynamoDB or RDS, CloudFront |
| Always-on, long-running or heavy work, or scale | Containers (ECS on Fargate, or Kubernetes) with caching and a content delivery network (CDN) |

Check the choice against IN-14: serverless functions have cold starts, and their length varies by runtime.

**Ties:** if answers conflict or two stacks fit equally, take the one that ships sooner within IN-13 and costs less within IN-15.

## Results

Write these down, then carry them into the PRD (users in section 1, features in section 5, constraints in section 7).

- Client runtime and framework
- Backend runtime, framework and build tool
- Serverless or containers
- One short reason for each choice, naming the rule
- A starter [architecture and data flow](data-flow.md) sketch
- A minimal repository skeleton (folders and key files) with one example endpoint or component
- Open questions
