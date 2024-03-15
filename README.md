# Payment Orchestration Architecture - Reference Implementation

A production-grade payment orchestration platform demonstrating multi-scheme routing, ISO 20022 message transformation, and cloud-native architecture patterns for financial services.

## 🎯 Project Overview

This repository showcases a **multi-scheme payment orchestration platform** supporting UK and European payment schemes:

- **Faster Payments Service (FPS)** - UK real-time payments
- **SEPA Instant Credit Transfer (SEPA-ICT)** - European instant payments  
- **CHAPS** - UK high-value payments
- **Bacs** - UK bulk payment processing

The architecture demonstrates enterprise-grade patterns for payment routing, validation, ISO 20022 message transformation, and scheme-specific processing.

---

## 🏗️ Architecture

### High-Level Design
```
Payment Channels → API Gateway → Orchestration Layer → Scheme Validators → ISO 20022 Transformation → Payment Gateways
```

### Key Components

**Payment Orchestrator**
- Intelligent routing based on currency, amount, and payment type
- Business rules engine for scheme selection
- Stateless design enabling horizontal scaling

**Scheme Validators**
- FPS: Validates £1M limit, GBP currency, UK account format
- SEPA: Validates €100K limit, EUR currency, IBAN format
- CHAPS: Validates business hours, high-value requirements
- Bacs: Validates bulk processing, 3-day cycle requirements

**ISO 20022 Message Factory**
- Builds standards-compliant pacs.008 messages
- Handles scheme-specific account formats (BBAN vs IBAN)
- Implements message enrichment and validation

---

## 💡 Key Features

### Multi-Scheme Routing
Automatic scheme selection based on:
- **Currency**: EUR → SEPA schemes, GBP → UK schemes
- **Amount**: >£1M → CHAPS, ≤£1M → FPS, >€100K → SEPA-CT
- **Type**: Bulk → Bacs (cost-optimized), Single → Real-time schemes

### ISO 20022 Compliance
- Standards-compliant pacs.008 message generation
- Scheme-specific field mapping (BBAN for UK, IBAN for EU)
- Validation against ISO 20022 schema

### Cloud-Native Architecture
- Serverless compute (AWS Lambda) for auto-scaling
- NoSQL database (DynamoDB) for sub-10ms transaction state
- Event-driven design with asynchronous processing
- Infrastructure as Code ready

### Error Handling
- Pre-submission validation catches errors early
- Exponential backoff retry logic for transient failures
- Dead letter queues for failed messages
- Structured error codes for customer feedback

---

## 📁 Repository Structure
```
payment-architecture-demo/
├── fps_message_validator.py           # Faster Payments validation logic
├── sepa_message_validator.py          # SEPA validation logic  
├── payment_orchestrator.py            # Multi-scheme routing engine
├── payment_schemes_comparison.md      # Detailed scheme analysis
├── architecture_diagrams.md           # Visual architecture documentation
├── payment_orchestrator_diagrams.md   # Mermaid diagrams
├── bacs_chaps_deep_dive.md           # UK schemes operational guide
├── architecture_frameworks_guide.md   # TOGAF/BIAN reference
└── README.md                          # This file