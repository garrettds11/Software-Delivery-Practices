@startuml
autonumber
skinparam style strictuml
skinparam sequenceMessageAlign center
skinparam MaxMessageSize 250
skinparam BoxPadding 10

actor "Requestor\n(Product Owner)" as PO
participant "Service Desk\n(Ticket System)" as SD
participant "Intake Assistant\n(Engineering Intake Bot)" as IA
participant "Solution Architect\n/ Tech Lead" as SA
participant "UX/Design" as UX
database "Backlog & Docs\n(PRD, OpenAPI, Tickets)" as DOCS
participant "Repo & CI\n(Git + Pipelines)" as REPO
participant "Dev Team\n(Implementation)" as DEV

== Phase 0: Request & Triage ==

PO -> SD : Submit new service ticket\n"Markdown File Library App"
SD -> IA : Notify new application request
IA -> PO : Acknowledge request\n+ explain intake process

== Phase 1: Intake & Requirements Gathering ==

IA -> PO : Run Application Intake Checklist\n(section-by-section Q&A)
loop For each checklist section
  PO --> IA : Provide answers\n(intent, UX, constraints, etc.)
end

IA -> PO : Ask follow-up questions\nfor gaps & ambiguities
PO --> IA : Clarify scope, constraints,\nsuccess metrics, edge cases

IA -> SA : Deliver structured intake summary\n+ initial assumptions

== Phase 2: Analysis, Feasibility & Design ==

SA -> SA : Analyze feasibility & risks\n(tech, timeline, security, data)
SA -> PO : Confirm MVP scope & boundaries\n(what’s in / out for v1)

SA -> UX : Request UX flows & key screens\n(for upload, browse, view)
UX --> SA : Provide low-fidelity wireframes\n+ interaction notes

SA -> DOCS : Draft Product Requirements Document (PRD)\n(features, NFRs, acceptance criteria)
SA -> PO : Review PRD & iterate to approval
PO --> SA : Approve PRD for MVP

== Phase 3: API & Integration Design (If Needed) ==

SA -> SA : Identify API needs\n(internal/external, file store, auth)
alt APIs required
  SA -> DOCS : Create OpenAPI spec draft
  SA -> PO : Review API contracts & adjust\nfor product needs
  PO --> SA : Approve API surface for MVP
else No external API
  SA -> DOCS : Note "no external API" decision\n& document internal interfaces
end

== Phase 4: Pre-Development Setup & Handoff ==

SA -> DOCS : Create initial backlog & milestones\n(epics, stories, v1 acceptance)
SA -> REPO : Define tech stack & repo skeleton\n(frontend, backend, infra)
REPO --> SA : Starter repo & CI pipeline ready

SA -> DEV : Handoff: PRD + OpenAPI + UX + backlog\n+ tech stack decisions

== Phase 5: First Stage of Development ==

DEV -> REPO : Initialize codebase\n(bootstrapped app + Hello World)
DEV -> DOCS : Update implementation notes\n& refine tickets as needed

@enduml
