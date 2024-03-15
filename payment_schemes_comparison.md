# UK & European Payment Schemes - Comparison Reference

**Author:** Deji Ewuola  
**Purpose:** Solutions Architect reference for payment scheme selection and orchestration  
**Date:** December 2025

---

## Executive Summary

This document provides a comprehensive comparison of major UK and European payment schemes. Essential knowledge for payment architects working on modernization initiatives like Santander's PagoNxt migration.

---

## Payment Schemes Comparison Matrix

| Attribute | FPS (Faster Payments) | SEPA-ICT | CHAPS | Bacs | SEPA-CT |
|-----------|----------------------|----------|-------|------|---------|
| **Geography** | UK only | 36 European countries | UK only | UK only | 36 European countries |
| **Currency** | GBP | EUR | GBP | GBP | EUR |
| **Speed** | Real-time (5-20 sec) | Instant (<10 sec) | Same day | 3 working days | 1-2 business days |
| **Max Amount** | £1,000,000 | €100,000 | Unlimited | Unlimited | Unlimited |
| **Settlement** | Real-time gross | Real-time | RTGS (Real-Time Gross Settlement) | Net settlement | TARGET2 |
| **Availability** | 24/7/365 | 24/7/365 | Business days only | Business days only | Business days only |
| **Cost** | Low-Medium | Low-Medium | High | Very Low | Low |
| **Use Cases** | Instant payments, P2P, urgent transfers | Cross-border instant, e-commerce | High-value, property, treasury | Salaries, Direct Debits, bulk | Standard cross-border |
| **ISO 20022** | pacs.008 | pacs.008 | pacs.008 | pain.001, pacs.003 | pacs.008 |
| **Account Format** | Sort Code + Account Number (BBAN) | IBAN | Sort Code + Account Number | Sort Code + Account Number | IBAN |
| **Cut-off Times** | None (24/7) | None (24/7) | Multiple daily (last ~17:00) | Day D-3 submission | Bank-specific |

---

## Detailed Scheme Analysis

### 1. Faster Payments Service (FPS)

**Overview:**  
UK's real-time payment system enabling instant transfers between UK bank accounts.

**Key Characteristics:**
- **Operator:** Pay.UK
- **Launch:** 2008
- **Participants:** All major UK banks
- **Settlement:** Through Bank of England RTGS

**Technical Details:**
- **Message Standard:** ISO 20022 (pacs.008 - FIToFICstmrCdtTrf)
- **Account Identification:** UK Sort Code (6 digits) + Account Number (8 digits) = BBAN format
- **Validation Requirements:**
  - Amount: £0.01 - £1,000,000
  - Currency: GBP only
  - Account number: Must be 8 digits
  - Sort code: Must be 6 digits
  - Reference: Max 18 characters

**Operational Constraints:**
- Immediate irrevocable settlement
- No batch processing
- Instant confirmation or rejection
- Full transaction traceability

**Business Rules:**
- Supports credit transfers only (no Direct Debits)
- Mandatory CoP (Confirmation of Payee) checks since 2019
- Strong Customer Authentication (SCA) required
- Real-time fraud screening

**Interview Talking Point:**  
*"FPS processes over 3 billion transactions annually. The architecture requires sub-second validation and routing to ensure the scheme's performance targets are met."*

---

### 2. SEPA Instant Credit Transfer (SEPA-ICT / SCT Inst)

**Overview:**  
European instant payment scheme enabling real-time EUR transfers across SEPA zone.

**Key Characteristics:**
- **Operator:** European Payments Council (EPC)
- **Launch:** 2017
- **Participants:** 2000+ banks across 36 countries
- **Settlement:** TARGET Instant Payment Settlement (TIPS) or RT1

**Technical Details:**
- **Message Standard:** ISO 20022 (pacs.008)
- **Account Identification:** IBAN (15-34 characters)
- **Settlement Method:** INDA (Interbank Direct Account)

**Validation Requirements:**
- Amount: €0.01 - €100,000
- Currency: EUR only
- IBAN: Valid format with correct country code and check digits
- End-to-end processing: Maximum 10 seconds

**Operational Constraints:**
- 24/7/365 availability mandatory
- 10-second maximum execution time
- Positive confirmation required
- Cannot be recalled once settled

**Business Rules:**
- Reachability: Must reach beneficiary bank within 10 seconds
- Structured remittance information supported
- Limited reject codes (technical or business)
- Adheres to EPC SCT Inst rulebook

**Interview Talking Point:**  
*"SEPA-ICT revolutionized cross-border payments in Europe. The 10-second rule means our orchestration layer must perform validation, transformation, and routing in under 5 seconds to meet SLA."*

---

### 3. CHAPS (Clearing House Automated Payment System)

**Overview:**  
UK high-value, same-day payment system for time-critical and large-value payments.

**Key Characteristics:**
- **Operator:** Bank of England
- **Launch:** 1984 (ISO 20022 migration completed 2023)
- **Participants:** ~30 direct participants
- **Settlement:** Real-Time Gross Settlement (RTGS)

**Technical Details:**
- **Message Standard:** ISO 20022 (pacs.008)
- **Account Identification:** UK BBAN or IBAN
- **Settlement:** Immediate and irrevocable via RTGS

**Validation Requirements:**
- Amount: No limit (commonly >£1M)
- Currency: GBP, EUR, USD (primarily GBP)
- Guaranteed same-day settlement if submitted before cut-off

**Operational Constraints:**
- Operating hours: Business days 06:00 - 18:00
- Multiple cut-off times throughout the day
- Last settlement window typically 17:00
- High transaction fees (£20-35 per payment)

**Use Cases:**
- Property transactions (house purchases)
- Large B2B payments
- Treasury operations
- Time-critical high-value transfers

**Interview Talking Point:**  
*"CHAPS is designed for certainty and finality. When orchestrating payments over £1M, the system routes to CHAPS automatically to guarantee same-day irrevocable settlement."*

---

### 4. Bacs (Bankers' Automated Clearing Services)

**Overview:**  
UK bulk payment system for Direct Credits and Direct Debits, processing 3-day cycles.

**Key Characteristics:**
- **Operator:** Pay.UK
- **Volume:** 6+ billion transactions annually
- **Participants:** All major UK banks
- **Settlement:** Net settlement via RTGS

**Technical Details:**
- **Message Standard:** Transitioning to ISO 20022 (pain.001, pacs.003)
- **Processing Cycle:** 3 working days
- **Account Identification:** UK BBAN

**Validation Requirements:**
- Amount: No limit (typically smaller values)
- Currency: GBP only
- Submission: Day D-3 for settlement on Day D

**Processing Cycle:**
- **Day 1 (D-3):** Submission deadline (typically 22:30)
- **Day 2 (D-2):** Processing and validation
- **Day 3 (D-1):** Pre-settlement notification
- **Day 4 (D):** Settlement and credit to beneficiary

**Use Cases:**
- Salary payments (Direct Credits)
- Direct Debits (bills, subscriptions, insurance)
- Bulk low-value payments
- Recurring payments

**Business Rules:**
- Supports both credits and debits
- AUDDIS (Automated Direct Debit Instruction Service)
- ADDACS (Automated Direct Debit Amendment and Cancellation Service)
- Advance notice requirements for Direct Debits

**Interview Talking Point:**  
*"Bacs remains the workhorse of UK payments for salary and Direct Debit processing. The 3-day cycle allows for batch optimization and cost-effective bulk processing, complementing real-time schemes like FPS."*

---

### 5. SEPA Credit Transfer (SEPA-CT / SCT)

**Overview:**  
Standard (non-instant) European credit transfer scheme for EUR payments.

**Key Characteristics:**
- **Operator:** European Payments Council
- **Settlement:** 1-2 business days
- **Coverage:** Same 36 SEPA countries as SEPA-ICT

**Technical Details:**
- **Message Standard:** ISO 20022 (pacs.008)
- **Account Identification:** IBAN
- **Settlement:** TARGET2 or domestic clearing

**Key Differences from SEPA-ICT:**
- No amount limit (vs €100K for SEPA-ICT)
- 1-2 day settlement (vs instant)
- Lower fees
- Business days only (vs 24/7)

**Use Cases:**
- Standard cross-border EUR payments
- Payments exceeding €100K
- Non-urgent transfers
- B2B invoices

---

## Orchestration Decision Matrix

### When to Route to Each Scheme:
```
IF currency = GBP AND amount <= £1M AND urgency = high
  → ROUTE TO: FPS

IF currency = GBP AND amount > £1M
  → ROUTE TO: CHAPS

IF currency = GBP AND type = bulk AND urgency = low
  → ROUTE TO: Bacs

IF currency = EUR AND amount <= €100K AND urgency = high
  → ROUTE TO: SEPA-ICT

IF currency = EUR AND (amount > €100K OR urgency = low)
  → ROUTE TO: SEPA-CT
```

---

## ISO 20022 Message Types by Scheme

| Message Type | Description | Used By |
|--------------|-------------|---------|
| **pacs.008** | FIToFICstmrCdtTrf (Financial Institution to Financial Institution Customer Credit Transfer) | FPS, SEPA-ICT, SEPA-CT, CHAPS |
| **pacs.002** | FIToFIPmtStsRpt (Payment Status Report - acknowledgment) | All schemes |
| **pacs.004** | PmtRtr (Payment Return) | All schemes |
| **pain.001** | CstmrCdtTrfInitn (Customer Credit Transfer Initiation) | Bacs, SEPA |
| **pain.008** | CstmrDrctDbtInitn (Customer Direct Debit Initiation) | Bacs SEPA Direct Debit |
| **camt.053** | BkToCstmrStmt (Bank to Customer Statement) | Reconciliation |

---

## Common Integration Patterns

### Pattern 1: Multi-Scheme Gateway
```
Payment Request → Orchestrator → Scheme Selection → Validator → ISO 20022 Builder → Gateway
```

### Pattern 2: Event-Driven Architecture
```
Request → Event Bus → Scheme Router → Async Validator → Message Queue → Gateway Connector
```

### Pattern 3: Strangler Fig (Legacy Migration)
```
API Layer → Route Decision → [Legacy System | New PagoNxt] → Scheme Gateway
```

---

## Key Architectural Considerations

### 1. **Idempotency**
- Payment submissions must be idempotent
- Use unique End-to-End ID for deduplication
- Implement at-least-once delivery with deduplication

### 2. **Error Handling**
- Distinguish between technical rejections and business rejections
- Implement retry logic with exponential backoff
- Dead letter queues for failed payments

### 3. **Reconciliation**
- Match pacs.008 (outbound) with pacs.002 (acknowledgment)
- Handle late confirmations and timeouts
- Daily camt.053 reconciliation

### 4. **Monitoring & Observability**
- Track scheme-specific SLAs (10 sec for SEPA-ICT, 20 sec for FPS)
- Alert on rejection rate thresholds
- Monitor settlement status

### 5. **Security & Compliance**
- PSD2 Strong Customer Authentication
- Confirmation of Payee (CoP) for UK
- Sanctions screening
- AML transaction monitoring

---

## Interview Preparation Tips

### Questions You Should Be Ready For:

1. **"When would you use FPS vs CHAPS?"**
   - *Answer: FPS for amounts ≤£1M with instant settlement; CHAPS for high-value >£1M requiring guaranteed same-day settlement and finality*

2. **"What's the difference between SEPA-ICT and SEPA-CT?"**
   - *Answer: SEPA-ICT is instant (<10 sec, max €100K, 24/7); SEPA-CT is standard (1-2 days, no limit, business days only)*

3. **"How would you handle a payment that fails FPS validation?"**
   - *Answer: Check if it exceeds £1M limit - route to CHAPS; check if non-urgent bulk - route to Bacs; otherwise return error to client with specific validation failure reason*

4. **"Explain the Bacs 3-day cycle"**
   - *Answer: D-3 submission, D-2 processing, D-1 pre-notification, D settlement. This allows batch optimization and cost-effective bulk processing*

---

## Glossary

- **BBAN:** Basic Bank Account Number (UK format: sort code + account number)
- **IBAN:** International Bank Account Number (European standard)
- **RTGS:** Real-Time Gross Settlement
- **CoP:** Confirmation of Payee (UK fraud prevention)
- **SCA:** Strong Customer Authentication (PSD2 requirement)
- **TIPS:** TARGET Instant Payment Settlement (ECB infrastructure)
- **RT1:** Real-Time 1 (EBA Clearing infrastructure for SEPA-ICT)

---

**End of Document**