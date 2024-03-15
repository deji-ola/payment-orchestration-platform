# Architecture Frameworks - Quick Reference Guide

**Purpose:** Interview prep for framework questions  
**Date:** 2024

---

## TOGAF (The Open Group Architecture Framework)

### What It Is:
Enterprise architecture methodology for designing, planning, implementing, and governing enterprise IT architecture.

### Key Concepts You Should Know:

**1. ADM (Architecture Development Method) - The Core Cycle:**
```
Preliminary → Architecture Vision → Business Architecture → 
Information Systems Architecture → Technology Architecture → 
Opportunities & Solutions → Migration Planning → Implementation → 
Architecture Change Management
```

**Interview Answer:**
> "TOGAF provides a structured approach to enterprise architecture. The ADM cycle guides you from understanding business requirements through to implementation and change management. For payment modernization, we'd use TOGAF to align technical architecture with business strategy - for example, defining the target architecture for PagoNxt migration while managing the transition from legacy systems."

---

**2. Architecture Views:**
- **Business Architecture:** Business strategy, governance, processes
- **Data Architecture:** Logical and physical data assets
- **Application Architecture:** Blueprint for applications and interactions
- **Technology Architecture:** Hardware, software, network infrastructure

**Interview Answer:**
> "In my payment orchestration work, I addressed multiple TOGAF views. The Application Architecture defined the orchestrator and validators. The Technology Architecture covered AWS Lambda, DynamoDB, and API Gateway. The Data Architecture defined transaction state management and ISO 20022 message structures."

---

**3. When to Mention TOGAF in Interview:**

✅ "I follow enterprise architecture principles aligned with TOGAF ADM"  
✅ "We created architecture views covering application, data, and technology layers"  
✅ "Our migration strategy followed a phased approach similar to TOGAF's migration planning"  

❌ Don't claim to be a "TOGAF expert" unless you're certified  
❌ Don't get lost in TOGAF jargon - keep it practical  

---

## BIAN (Banking Industry Architecture Network)

### What It Is:
Standard framework specifically for banking that defines service-oriented architecture and reusable business components.

### Key Concepts You Should Know:

**1. Service Domains:**
BIAN defines ~300 standardized service domains. For payments, key ones include:

- **Payment Execution:** Processing payment instructions
- **Payment Order:** Managing payment orders
- **ACH (Automated Clearing House):** Batch payment processing
- **Card Authorization:** Card payment processing
- **Account Management:** Managing customer accounts

**Interview Answer:**
> "BIAN provides standardized service domains that align well with payment architecture. Our orchestrator maps to BIAN's Payment Execution domain, while scheme-specific validators align with domains like ACH for Bacs processing. This standardization helps with integration and future extensibility."

---

**2. BIAN Service Landscape:**
```
┌─────────────────────────────────────────────┐
│        Customer & Channel Management        │
├─────────────────────────────────────────────┤
│         Product & Service Domain            │
│  (Payment Order, Payment Execution)         │
├─────────────────────────────────────────────┤
│      Operational Service Domain             │
│  (Transaction Processing, Clearing)         │
├─────────────────────────────────────────────┤
│     Infrastructure Service Domain           │
│  (Security, Monitoring, Audit)              │
└─────────────────────────────────────────────┘
```

**Interview Answer:**
> "BIAN's layered approach influenced our architecture. The payment orchestrator sits in the Product & Service layer, operational processing happens in validators and ISO 20022 builders, and infrastructure concerns like monitoring and audit are separated as cross-cutting concerns."

---

**3. BIAN Benefits for Payment Modernization:**
- **Standardization:** Common language across banks
- **Reusability:** Service components can be reused
- **Integration:** Easier to integrate with other BIAN-compliant systems
- **Vendor-neutral:** Not tied to specific technology

**Interview Answer:**
> "For PagoNxt migration, BIAN provides a useful reference model. Even though we're not strictly BIAN-compliant, the service domain concepts help structure our architecture and ensure we're thinking about reusable components rather than monolithic solutions."

---

**4. When to Mention BIAN in Interview:**

✅ "I'm familiar with BIAN's service domain approach for banking"  
✅ "Our payment architecture aligns with BIAN concepts like Payment Execution"  
✅ "BIAN provides useful patterns for financial services architecture"  

❌ Don't claim deep BIAN expertise unless you've actually used it  
❌ Keep it high-level - most interviewers know it conceptually too  

---

## C4 Model (Context, Containers, Components, Code)

### What It Is:
Simple way to visualize software architecture at different levels of abstraction.

**The 4 Levels:**

**Level 1 - System Context:**
```
[People/Systems] → [Your System] → [External Systems]
```
Shows your system in the context of users and external systems.

**Level 2 - Container:**
```
Shows major technology choices: Web App, API, Database, Message Queue
```

**Level 3 - Component:**
```
Shows components within a container: Controllers, Services, Repositories
```

**Level 4 - Code:**
```
UML class diagrams (rarely needed in interviews)
```

**Interview Application:**
> "Our architecture diagrams follow C4 principles. The high-level design shows system context - channels, orchestrator, and scheme gateways. The detailed view shows containers - Lambda functions, DynamoDB, API Gateway. This makes it easy to discuss architecture at the right level of detail for different stakeholders."

---

## ArchiMate

### What It Is:
Visual modeling language for enterprise architecture (often used with TOGAF).

**Key Point:** You don't need to know ArchiMate in detail!

**Interview Answer if Asked:**
> "I'm familiar with ArchiMate as a modeling notation for enterprise architecture. While I typically use simpler box-and-arrow diagrams or C4 notation for stakeholder communication, I understand ArchiMate provides more formal notation for business, application, and technology layers."

---

## Interview Strategy for Frameworks

### If They Ask: "Do you know TOGAF?"

**Good Answer:**
> "I'm familiar with TOGAF principles, particularly the ADM cycle and the concept of architecture views. In my payment architecture work, I applied similar structured approaches - defining business requirements, designing application and data architecture, and planning migration strategies. While I'm not TOGAF-certified, I follow enterprise architecture best practices aligned with the framework."

### If They Ask: "Have you used BIAN?"

**Good Answer:**
> "I'm familiar with BIAN as a banking industry standard. The service domain concept influenced how we structured our payment architecture - for example, separating payment execution from clearing and settlement. BIAN provides useful patterns for financial services, though our specific implementation was tailored to our technology stack and requirements."

### If They Ask: "How do you document architecture?"

**Good Answer:**
> "I use multiple approaches depending on the audience. For executives, I create high-level system context diagrams showing business value. For engineers, I provide detailed component diagrams and sequence flows. For governance, I document architecture decision records explaining choices and trade-offs. This aligns with C4 model thinking - different levels of abstraction for different stakeholders."

---

## Key Takeaway

**You DON'T need to be a framework expert!**

**You DO need to show:**
✅ Awareness of industry standards  
✅ Structured thinking about architecture  
✅ Ability to explain decisions  
✅ Experience with layered/service-oriented approaches  

**Interview Confidence:**
> "I follow enterprise architecture principles and am familiar with frameworks like TOGAF and BIAN. While I'm not certified in these, I apply structured approaches to architecture - defining clear layers, documenting decisions, and ensuring alignment between business needs and technical solutions."

---

**End of Frameworks Guide**