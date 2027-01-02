> This is a simple PRD format to get a project in flight quickly whether it is new or preexisting. For a new project, write the "As-Is" sections as the intended v1.

**Related:** delivery sequence phase 2, Requirements ([diagram](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/software-delivery-sequence.svg), [source](https://garrettds11.github.io/Software-Delivery-Practices/diagrams/software-delivery-sequence.puml)) · [spec-driven development](https://garrettds11.github.io/Software-Delivery-Practices/templates/spec-driven.html) · [application intake](https://garrettds11.github.io/Software-Delivery-Practices/templates/intake.html) · [RTM](https://garrettds11.github.io/Software-Delivery-Practices/templates/requirements_traceability.html) · [CTM](https://garrettds11.github.io/Software-Delivery-Practices/templates/ctm.html) · [data flow](https://garrettds11.github.io/Software-Delivery-Practices/templates/data-flow.html) · [threat model](https://garrettds11.github.io/Software-Delivery-Practices/templates/threat-model.html) · [API design](https://garrettds11.github.io/Software-Delivery-Practices/templates/api.html) · [work tracking](https://garrettds11.github.io/Software-Delivery-Practices/templates/work-tracking.html)

---

# **📄 PRODUCT REQUIREMENTS DOCUMENT (PRD) TEMPLATE**

## **How to use it**

1. **Get your own copy:** <a href="Standard_PRD_Template.md" download>download the Markdown</a> and save it as `docs/prd.md` in your project, or fork the repository. It is [CC0](https://garrettds11.github.io/Software-Delivery-Practices/LICENSE-TEMPLATES): no credit needed.
2. **Fill it in.** If you used the optional [application intake](https://garrettds11.github.io/Software-Delivery-Practices/templates/intake.html), its answers cover users (section 1), features (5) and constraints (7).
3. **Write the requirements** in their own file, `docs/req.md`, as section 6 describes. They are traced in the [RTM](https://garrettds11.github.io/Software-Delivery-Practices/templates/requirements_traceability.html).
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

Requirements live in their own file, `docs/req.md`, not in this PRD: they keep changing after the PRD is settled. Start it from the [requirements template](https://garrettds11.github.io/Software-Delivery-Practices/templates/Requirements_Template.html).

Work through the features in section 5, one at a time:

* What must the system do? One behavior each, written as “The system SHALL…”
* How will a test tell that it works?
* What happens with bad input, no permission or a failure?
* Who asked for it?

An agent helping with this asks these questions, writes the answers into `req.md` and does not invent them.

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