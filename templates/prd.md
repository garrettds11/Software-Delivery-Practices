> This is a simple PRD format to get a project in flight quickly whether it is new or preexisting. For a new project, write the "As-Is" sections as the intended v1.

**Related:** delivery sequence phase 2, Requirements ([diagram](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/software-delivery-sequence.svg), [source](../diagrams/software-delivery-sequence.puml)) · [spec-driven development](spec-driven.md) · [application intake](intake.md) · [RTM](rtm.md) · [CTM](ctm.md) · [data flow](data-flow.md) · [threat model](threat-model.md) · [API design](api.md) · [work tracking](work-tracking.md)

---

# **📄 PRODUCT REQUIREMENTS DOCUMENT (PRD) TEMPLATE**

## **How to use it**

1. **Get your own copy:** <a href="prd.md" download>download the Markdown</a> into your project, or fork the repository. It is [CC0](../LICENSE-TEMPLATES): no credit needed.
2. **Fill it in.** If you used the optional [application intake](intake.md), its answers cover users (section 1), features (5) and constraints (7).
3. **Number the requirements** in section 6 (`REQ-001`, `REQ-002`), give each an acceptance criterion, and trace them in the [RTM](rtm.md).
4. **Make it yours:** add, drop or rename sections to fit the project. Mark what you do not know yet as open instead of guessing.

---

## **Headings overview**

* [1. Product Overview](#1-product-overview)
* [2. Current State Summary (As-Is)](#2-current-state-summary-as-is)
* [3. Goals & Non-Goals](#3-goals--non-goals)
* [4. Users & Use Cases](#4-users--use-cases)
* [5. Product Features (As-Is)](#5-product-features-as-is)
* [6. Requirements (As-Is Behavior)](#6-requirements-as-is-behavior)
* [7. Technical Constraints](#7-technical-constraints)
* [8. Architecture (As-Is)](#8-architecture-as-is)
* [9. Risks & Issues](#9-risks--issues)
* [10. Future Considerations (Out of Scope)](#10-future-considerations-out-of-scope)

---

## **1. Product Overview**

* **Product Name**
* **One-sentence description**
* **Primary purpose**
* **Target users**
* **High-level value proposition**

---

## **2. Current State Summary (As-Is)**

* **What the product does today**
* **What the UI does today**
* **What backend/infrastructure exists today**
* **Status of authentication**
* **Status of features**
* **Current limitations / known gaps**

---

## **3. Goals & Non-Goals**

### **3.1 Goals (As-Is Intent)**

What the product is *supposed* to accomplish in v0.1.

### **3.2 Non-Goals**

What is explicitly **not** in scope right now.

---

## **4. Users & Use Cases**

### **4.1 User Personas**

### **4.2 Core Use Cases (As-Is)**

---

## **5. Product Features (As-Is)**

### **5.1 Authentication**

### **5.2 Interface**

### **5.3 API**

### **5.4 UI Components**

### **5.5 Deployment & Hosting**

---

## **6. Requirements (As-Is Behavior)**

This section captures EXACT required behavior for the current build.

Must be written as “The system SHALL…”

Give each requirement an acceptance criterion that a test can check. For a small project, this section is the software requirements specification (SRS).

| ID | Requirement | Acceptance criterion |
|---|---|---|
| REQ-{{NNN}} | The system SHALL {{behavior}} | Given {{starting state}}, when {{action}}, then {{result}} |

---

## **7. Technical Constraints**

---

## **8. Architecture (As-Is)**

### **8.1 System Diagram (Text Description or Diagram)**

### **8.2 Data Flow**

### **8.3 Dependencies**

---

## **9. Risks & Issues**

List all known problems right now:

---

## **10. Future Considerations (Out of Scope)**

A small section for where the product may be going later—but not in scope for AS-IS.

---