# Payment Orchestrator - Visual Architecture Diagrams

**Purpose:** Solutions Architect reference for whiteboarding and portfolio  
**Date:** 2024

---

## Diagram 1: High-Level System Architecture
```mermaid
graph TB
    subgraph "External Channels"
        Mobile[Mobile Banking App]
        Web[Web Banking Portal]
        API[Corporate API]
    end

    subgraph "API Layer"
        Gateway[API Gateway<br/>- Authentication<br/>- Rate Limiting<br/>- Routing]
    end

    subgraph "Orchestration Layer"
        Orchestrator[Payment Orchestrator<br/>- Scheme Selection<br/>- Business Rules<br/>- Message Routing]
    end

    subgraph "Validation Layer"
        FPS_Val[FPS Validator<br/>- £1M limit<br/>- GBP only<br/>- UK accounts]
        SEPA_Val[SEPA Validator<br/>- €100K limit<br/>- EUR only<br/>- IBAN format]
        CHAPS_Val[CHAPS Validator<br/>- Unlimited<br/>- Business hours<br/>- High value]
        Bacs_Val[Bacs Validator<br/>- Bulk payments<br/>- 3-day cycle<br/>- Direct Debits]
    end

    subgraph "Message Transformation"
        ISO_FPS[ISO 20022 Builder<br/>pacs.008 - BBAN]
        ISO_SEPA[ISO 20022 Builder<br/>pacs.008 - IBAN]
        ISO_CHAPS[ISO 20022 Builder<br/>pacs.008 - RTGS]
        ISO_Bacs[ISO 20022 Builder<br/>pain.001 - Batch]
    end

    subgraph "Scheme Gateways"
        FPS_GW[FPS Gateway<br/>Pay.UK]
        SEPA_GW[SEPA Gateway<br/>RT1/TIPS]
        CHAPS_GW[CHAPS Gateway<br/>Bank of England RTGS]
        Bacs_GW[Bacs Gateway<br/>Pay.UK]
    end

    subgraph "Data & Monitoring"
        DB[(Transaction Store<br/>DynamoDB)]
        Logs[CloudWatch Logs]
        Metrics[CloudWatch Metrics]
    end

    Mobile --> Gateway
    Web --> Gateway
    API --> Gateway
    
    Gateway --> Orchestrator
    
    Orchestrator --> FPS_Val
    Orchestrator --> SEPA_Val
    Orchestrator --> CHAPS_Val
    Orchestrator --> Bacs_Val
    
    FPS_Val --> ISO_FPS
    SEPA_Val --> ISO_SEPA
    CHAPS_Val --> ISO_CHAPS
    Bacs_Val --> ISO_Bacs
    
    ISO_FPS --> FPS_GW
    ISO_SEPA --> SEPA_GW
    ISO_CHAPS --> CHAPS_GW
    ISO_Bacs --> Bacs_GW
    
    Orchestrator --> DB
    Orchestrator --> Logs
    Orchestrator --> Metrics
    
    style Orchestrator fill:#ff9999
    style Gateway fill:#99ccff
    style DB fill:#99ff99
```

**What This Shows:**
- Clear separation of concerns (channels → gateway → orchestration → validation → transformation → gateways)
- Multiple scheme support (FPS, SEPA, CHAPS, Bacs)
- Cross-cutting concerns (database, logging, monitoring)

**Whiteboard Tip:** Draw the layers top-to-bottom, emphasize the orchestrator as the "brain" making routing decisions

---

## Diagram 2: Payment Routing Decision Flow
```mermaid
flowchart TD
    Start[Payment Request Received] --> Extract[Extract:<br/>Currency, Amount, Type]
    Extract --> CurrencyCheck{Currency?}
    
    CurrencyCheck -->|EUR| EurAmount{Amount ≤ €100K?}
    CurrencyCheck -->|GBP| GbpType{Type?}
    CurrencyCheck -->|Other| Unsupported[Return Error:<br/>Currency Not Supported]
    
    EurAmount -->|Yes| SEPA_ICT[Route to SEPA-ICT<br/>Instant Settlement]
    EurAmount -->|No| SEPA_CT[Route to SEPA-CT<br/>Standard Settlement]
    
    GbpType -->|Bulk| Bacs[Route to Bacs<br/>3-Day Batch]
    GbpType -->|Single| GbpAmount{Amount?}
    
    GbpAmount -->|≤ £1M| FPS[Route to FPS<br/>Real-Time Settlement]
    GbpAmount -->|> £1M| CHAPS[Route to CHAPS<br/>Same-Day RTGS]
    
    SEPA_ICT --> Validate[Validate Against<br/>Scheme Rules]
    SEPA_CT --> Validate
    Bacs --> Validate
    FPS --> Validate
    CHAPS --> Validate
    
    Validate --> Valid{Valid?}
    Valid -->|Yes| Transform[Transform to<br/>ISO 20022]
    Valid -->|No| Error[Return Validation<br/>Errors to Client]
    
    Transform --> Submit[Submit to<br/>Scheme Gateway]
    Submit --> End[Record Transaction<br/>& Return Response]
    
    style Start fill:#99ccff
    style SEPA_ICT fill:#99ff99
    style FPS fill:#99ff99
    style CHAPS fill:#99ff99
    style Bacs fill:#99ff99
    style Error fill:#ff9999
```

**What This Shows:**
- Business logic for scheme selection
- Decision criteria clearly visible (currency, amount, type)
- Error paths and validation

**Whiteboard Tip:** Start with "Payment comes in" → "Check currency" → "Check amount" → "Route to scheme"

---

## Diagram 3: FPS Payment Sequence (Real-Time Flow)
```mermaid
sequenceDiagram
    participant Customer
    participant API
    participant Orchestrator
    participant FPS_Validator
    participant ISO_Builder
    participant FPS_Gateway
    participant BoE as Bank of England RTGS

    Customer->>API: POST /payments<br/>{amount: 5000, currency: GBP}
    API->>Orchestrator: Validate & Route Payment
    
    Note over Orchestrator: Decision: GBP + £5K<br/>→ Route to FPS
    
    Orchestrator->>FPS_Validator: Validate FPS Rules
    FPS_Validator->>FPS_Validator: Check Amount ≤ £1M ✓<br/>Check Currency = GBP ✓<br/>Check Account Format ✓
    FPS_Validator-->>Orchestrator: Validation PASSED
    
    Orchestrator->>ISO_Builder: Build pacs.008 Message
    ISO_Builder-->>Orchestrator: ISO 20022 Message Ready
    
    Orchestrator->>FPS_Gateway: Submit pacs.008
    FPS_Gateway->>BoE: Real-Time Settlement
    BoE-->>FPS_Gateway: Settlement Confirmed
    FPS_Gateway-->>Orchestrator: pacs.002 Acknowledgment
    
    Orchestrator->>API: Payment Successful
    API->>Customer: 200 OK - Payment Complete<br/>(5-20 seconds total)
    
    Note over Customer,BoE: End-to-End: 5-20 seconds
```

**What This Shows:**
- Time-based flow (sequence matters!)
- Validation happens BEFORE ISO 20022 creation
- Real-time settlement acknowledgment

**Whiteboard Tip:** Draw timeline left-to-right, show validation gates, emphasize speed (5-20 seconds)

---

## Diagram 4: Component Interaction (Orchestrator Internal)
```mermaid
graph LR
    subgraph "Payment Orchestrator"
        Router[Routing Engine]
        Rules[Business Rules Engine]
        Validator[Validation Framework]
        Transformer[ISO 20022 Factory]
        ErrorHandler[Error Handler]
        StateManager[State Manager]
    end

    Input[Payment Request] --> Router
    Router --> Rules
    Rules --> Validator
    Validator -->|Valid| Transformer
    Validator -->|Invalid| ErrorHandler
    Transformer --> Gateway[Scheme Gateway]
    
    StateManager -.->|Track Status| Router
    StateManager -.->|Track Status| Validator
    StateManager -.->|Track Status| Transformer
    
    ErrorHandler --> Response[Error Response]
    Gateway --> Response[Success Response]
    
    DB[(DynamoDB)] -.->|Read/Write| StateManager
    
    style Router fill:#ffcc99
    style Validator fill:#99ccff
    style Transformer fill:#99ff99
    style ErrorHandler fill:#ff9999
```

**What This Shows:**
- Internal components of orchestrator
- Data flow between components
- State management cross-cutting concern

**Whiteboard Tip:** Show this when asked "How does the orchestrator actually work internally?"

---

## Diagram 5: Multi-Scheme Comparison (Side-by-Side)
```mermaid
graph TB
    subgraph "FPS"
        FPS_In[GBP Payment<br/>£50,000] --> FPS_Val[Validate<br/>≤ £1M]
        FPS_Val --> FPS_ISO[pacs.008<br/>BBAN format]
        FPS_ISO --> FPS_Out[Real-Time<br/>5-20 seconds]
    end

    subgraph "SEPA"
        SEPA_In[EUR Payment<br/>€50,000] --> SEPA_Val[Validate<br/>≤ €100K]
        SEPA_Val --> SEPA_ISO[pacs.008<br/>IBAN format]
        SEPA_ISO --> SEPA_Out[Instant<br/><10 seconds]
    end

    subgraph "CHAPS"
        CHAPS_In[GBP Payment<br/>£2,000,000] --> CHAPS_Val[Validate<br/>Unlimited]
        CHAPS_Val --> CHAPS_ISO[pacs.008<br/>RTGS]
        CHAPS_ISO --> CHAPS_Out[Same Day<br/>Business Hours]
    end

    subgraph "Bacs"
        Bacs_In[GBP Bulk<br/>1000 payments] --> Bacs_Val[Validate<br/>Batch]
        Bacs_Val --> Bacs_ISO[pain.001<br/>Bulk format]
        Bacs_ISO --> Bacs_Out[3 Working Days<br/>Cost-effective]
    end

    style FPS_Out fill:#99ff99
    style SEPA_Out fill:#99ff99
    style CHAPS_Out fill:#ffcc99
    style Bacs_Out fill:#99ccff
```

**What This Shows:**
- Quick comparison of all schemes
- Input → Validation → Message → Outcome for each

**Whiteboard Tip:** Use this to answer "Compare the schemes" - draw all four side-by-side

---

## Diagram 6: Error Handling & Retry Logic
```mermaid
stateDiagram-v2
    [*] --> Received
    Received --> Validating
    
    Validating --> Valid: Passes Rules
    Validating --> ValidationError: Fails Rules
    
    Valid --> BuildingMessage
    BuildingMessage --> Submitting
    
    Submitting --> Acknowledged: pacs.002 received
    Submitting --> Timeout: No response (30s)
    Submitting --> Rejected: Scheme rejected
    
    Timeout --> Retry: Attempt 1-3
    Retry --> Submitting
    Retry --> Failed: Max retries exceeded
    
    Rejected --> CheckReason
    CheckReason --> Retry: Temporary (e.g., timeout)
    CheckReason --> Failed: Permanent (e.g., invalid account)
    
    Acknowledged --> Settled
    ValidationError --> [*]
    Failed --> [*]
    Settled --> [*]
```

**What This Shows:**
- State machine approach to payment lifecycle
- Retry logic for transient failures
- Permanent vs temporary errors

**Whiteboard Tip:** Draw state bubbles, show happy path vs error paths

---

## How to Use These Diagrams in Interview

### Scenario 1: "Explain your payment architecture"

**Start with Diagram 1 (HLD)**:
1. Draw the layers (channels → gateway → orchestrator → validators → gateways)
2. Point to orchestrator: "This is where routing decisions happen"
3. Show multiple schemes: "We support FPS, SEPA, CHAPS, and Bacs"
4. Point to database: "Transaction state tracked for idempotency and audit"

### Scenario 2: "How do you decide which scheme to use?"

**Use Diagram 2 (Decision Flow)**:
1. Draw decision tree: "First check currency"
2. "If EUR → check amount for SEPA-ICT vs SEPA-CT"
3. "If GBP → check if bulk (Bacs) or single payment"
4. "For single GBP → check amount threshold (£1M splits FPS vs CHAPS)"

### Scenario 3: "Walk me through a payment end-to-end"

**Use Diagram 3 (Sequence)**:
1. Draw timeline left-to-right
2. Show customer request → API → orchestrator
3. Show validation gate: "Caught errors early, before ISO 20022 creation"
4. Show real-time settlement: "5-20 seconds total"
5. Emphasize: "Synchronous for user experience, async underneath"

### Scenario 4: "How does the orchestrator work internally?"

**Use Diagram 4 (Component Interaction)**:
1. "Routing engine determines scheme"
2. "Business rules engine applies policies"
3. "Validation framework checks scheme-specific rules"
4. "ISO 20022 factory builds correct message format"
5. "State manager tracks progress, writes to DynamoDB"

---

## Practice Exercise: Draw on Paper NOW

**Your Task:** 
1. Get a blank piece of paper
2. Draw Diagram 1 (HLD) from memory
3. Time yourself (5 minutes max)
4. Check against the diagram above

**Why?** In the interview, you'll draw on a whiteboard. Practice now!

---

**End of Visual Architecture Diagrams**