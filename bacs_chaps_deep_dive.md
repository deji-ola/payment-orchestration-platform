# Bacs & CHAPS - Operational Deep-Dive

**Focus:** UK Payment Schemes - Technical Reference  
**Date:** March 2024

---

## Part 1: Bacs (Bankers' Automated Clearing Services)

### Overview

Bacs is the UK's bulk payment system, processing over **6 billion transactions annually** worth more than **£5 trillion**. It's the backbone of UK recurring payments.

**Key Statistics:**
- Volume: 6+ billion transactions/year
- Value: £5+ trillion/year
- Market share: ~90% of recurring payments
- Processing cycle: 3 working days
- Participants: All major UK banks

---

### The 3-Day Bacs Cycle

**Day 1 (D-3) - Submission Day:**
- Deadline: 22:30 (10:30 PM)
- Banks submit payment instruction files
- File formats: Standard 18 (legacy) or ISO 20022 (pain.001)
- Files contain batch of payments (could be thousands)

**Day 2 (D-2) - Processing Day:**
- Bacs validates all files
- Checks for errors, duplicates, invalid account details
- Inter-bank obligations calculated
- Files distributed to receiving banks
- Any errors reported back to sending bank

**Day 3 (D-1) - Pre-Notification Day:**
- Receiving banks get advance notice via BACSTEL-IP
- Banks prepare to credit/debit accounts
- Customer notifications sent (for Direct Debits)
- Final validation checks

**Day 4 (D) - Settlement Day:**
- Funds actually move between accounts
- Credits applied from 09:00
- Debits taken throughout the day
- Net settlement via RTGS (Bank of England)
- Customer sees money in account

---

### Bacs Payment Types

#### 1. Direct Credit (Bacs Credit)

**Use Cases:**
- Salary payments
- Pension payments
- Supplier payments
- Tax refunds
- Benefits payments

**Characteristics:**
- Push payment (payer initiates)
- One-time or recurring
- Sender controls timing
- Cannot be reversed once processed
- Requires payee consent for recurring

**Volume:** ~3 billion/year

---

#### 2. Direct Debit

**Use Cases:**
- Bill payments (utilities, phone, council tax)
- Subscription services
- Loan/mortgage repayments
- Regular donations

**Characteristics:**
- Pull payment (payee initiates)
- Recurring by nature
- Payee controls timing and amount
- Protected by Direct Debit Guarantee
- Requires signed mandate from payer

**Volume:** ~4 billion/year

**Direct Debit Guarantee:**
- Full refund if error made
- Advance notice of changes required
- Can cancel at any time
- Bank liable for mistakes
- Consumer protection scheme

---

### Bacs Operational Services

#### AUDDIS (Automated Direct Debit Instruction Service)

**Purpose:** Electronic submission and management of Direct Debit mandates

**Workflow:**
```
Customer signs DD mandate → Payee submits via AUDDIS → Bacs validates → Bank updates records
(paper or online)         (electronic file)          (3 days)        (account flagged)
```

**Key Points:**
- 3-working-day processing
- Validates sort code and account number
- Returns confirmation or rejection
- Replaces paper mandate lodgement

---

#### ADDACS (Automated Direct Debit Amendment and Cancellation Service)

**Purpose:** Notify payees of changes to payer accounts

**Scenarios:**
- Account closed
- Account switched to new bank
- Customer cancelled Direct Debit
- Insufficient funds (multiple times)

**Workflow:**
```
Bank detects change → ADDACS report generated → Payee receives notification → Payee updates records
(account closed)      (via Bacs)                (3 days)                     (stops payments)
```

---

### Bacs Message Formats

#### Legacy: Standard 18

**Structure:**
```
VOL1  - Volume Header (file level)
HDR1  - Header Record 1 (submission details)
UHL1  - User Header Label (sender info)
[Payment Records] - Individual transactions
UTL1  - User Trailer Label (totals)
EOF1  - End of File
```

**Example Payment Record (simplified):**
```
0 - Record type (0 = payment)
99 - Destination sort code
12345678 - Account number
0000150000 - Amount (£1,500.00 in pence)
ACME CORP - Originator name
SALARY DEC - Reference
```

---

#### Modern: ISO 20022

**Message Types:**
- **pain.001:** Customer Credit Transfer Initiation
- **pain.008:** Customer Direct Debit Initiation
- **pacs.003:** FI to FI Customer Direct Debit

**Key Differences from FPS pacs.008:**
- Uses pain.001 (customer initiation) not pacs.008 (bank-to-bank)
- ReqdExctnDt (requested execution date) field critical for D-day
- Batch-oriented (many transactions in one message)
- Lower urgency indicators

---

### Bacs Architecture Considerations

#### Orchestration Decision Logic

**Route to Bacs when:**
- Payment type = direct_debit (Bacs is ONLY option for DD in UK)
- Payment type = bulk AND transaction count > 100
- Payment is recurring AND not urgent
- Execution date > today + 3 days (future-dated)

**Why Choose Bacs Over FPS:**
- **Cost:** ~10-20p per transaction vs £0.50-1.00 for FPS
- **Bulk:** Single file for thousands of payments
- **Predictability:** Known settlement date for cash flow
- **Direct Debit:** Only scheme supporting pull payments in UK

---

## Part 2: CHAPS (Clearing House Automated Payment System)

### Overview

CHAPS is the UK's **high-value, same-day payment system**. It's the "big brother" of FPS, used for time-critical and large-value transfers.

**Key Statistics:**
- Daily volume: ~190,000 payments
- Daily value: £350+ billion
- Average payment: £1.8 million
- Operating hours: 06:00 - 18:00 (business days)
- Settlement: Real-Time Gross Settlement (RTGS)

---

### CHAPS vs FPS Comparison

| Attribute | CHAPS | FPS |
|-----------|-------|-----|
| **Max Amount** | Unlimited | £1,000,000 |
| **Settlement** | Immediate via RTGS | Immediate via RTGS |
| **Operating Hours** | 06:00-18:00 (business days) | 24/7/365 |
| **Cost per txn** | £20-35 | ~£0.50 |
| **Guarantee** | Irrevocable, guaranteed | Irrevocable |
| **Use Case** | High-value, time-critical | Standard urgent |
| **ISO 20022** | pacs.008 (since June 2023) | pacs.008 |

**Key Insight:** FPS replaced most CHAPS volume for amounts <£1M, but CHAPS remains essential for:
- Payments > £1M
- Property completions (guaranteed funds for solicitors)
- Treasury operations
- Time-critical B2B payments requiring certainty

---

### CHAPS Operating Day Timeline
```
06:00        08:00        12:00        15:00        17:00    18:00
  |            |            |            |            |         |
System       Morning      Midday       Final        Last     System
Opens        Peak         Window       Window       Cutoff   Closes
           (Property                                (Most
            purchases)                               banks)
```

**Critical Cut-offs:**
- **17:00:** Last submission for most banks
- **17:15:** Final settlement window
- **18:00:** System closes
- **Next day 06:00:** System reopens

**Weekend/Holiday Impact:**
- CHAPS does NOT operate weekends or bank holidays
- Friday CHAPS payment settles Friday
- Monday deadline for weekend payments
- Critical for property chains and business deadlines

---

### CHAPS Use Cases

#### 1. Property Transactions

**Why CHAPS, not FPS?**
- Guaranteed settlement (solicitors won't release keys on FPS due to fraud risk)
- Unlimited amount (many properties > £1M)
- Irrevocable and immediate
- Industry standard for conveyancing

**Volume:** ~30,000 property CHAPS per day

---

#### 2. Treasury Operations

**Scenarios:**
- Interbank lending
- Foreign exchange settlement (GBP leg)
- Bond settlements
- Derivative collateral movements
- Capital calls

**Why CHAPS?**
- Time-critical (market closes, FX deadlines)
- Large values (often £10M+)
- Guaranteed finality for regulatory capital
- Supports wholesale financial markets

---

#### 3. Large B2B Payments

**Examples:**
- Aircraft purchase
- Commercial property
- M&A transactions
- Payments > £1M (exceeds FPS limit)
- Business-critical timing requiring certainty

---

### CHAPS Technical Architecture

#### Message Standard: ISO 20022 (Since June 2023)

**Migration:** CHAPS migrated from proprietary format to ISO 20022 in June 2023.

**Message Type:** pacs.008 (same as FPS, but different settlement method indicator)

**Key Differences from FPS pacs.008:**
- **SvcLvl = URGP** (Urgent Priority) - indicates high priority
- **Settlement via RTGS accounts** (not prefunded pool like FPS)
- **Single transaction per message** (not batched like Bacs)

---

### CHAPS Settlement: RTGS Explained

**RTGS (Real-Time Gross Settlement):**

**Key Characteristics:**
- **Real-time:** Settlement happens instantly
- **Gross:** Each transaction settles individually (not netted)
- **Irrevocable:** Once settled, cannot be reversed
- **Central bank money:** Ultimate finality (not just commercial bank money)

**Contrast with Bacs:**
- Bacs = **Net settlement** (all payments offset, net amount moved once per day)
- CHAPS = **Gross settlement** (each payment moves funds immediately)

---

### Orchestration Logic: When to Route to CHAPS

**Route to CHAPS when:**
- Amount > £1,000,000 (forced - FPS can't handle it)
- Payment type = 'property' AND amount > £250,000 (industry expectation)
- Urgency = 'critical' AND amount > £500,000 AND is_business_hours()
- High-value treasury operations during business hours

**Don't route to CHAPS when:**
- Outside business hours (CHAPS unavailable - use FPS or queue)
- Weekend/bank holiday (must queue or use FPS)
- Amount under £100K and no special requirement (FPS is cheaper)

---

### CHAPS Error Handling

#### Common Rejection Scenarios

| Reject Code | Reason | Remediation |
|-------------|--------|-------------|
| **AC01** | Incorrect account number | Validate account before submission |
| **AC04** | Account closed | Check account status via CoP |
| **AG01** | Transaction forbidden | Check recipient can receive CHAPS |
| **AM05** | Duplicate payment | Implement idempotency checks |
| **NARR** | Narrative (fraud/sanctions) | Manual review required |

**Timeout Handling:**
- CHAPS payments should settle within **seconds**
- If no pacs.002 (ack) within 2 minutes → investigate
- If no settlement confirmation within 5 minutes → escalate
- Cannot assume failure (may have settled but notification delayed)

---

### CHAPS Cost-Benefit Analysis

**Decision Matrix:**
- **Amount > £1M:** CHAPS (forced - only option)
- **Property transaction:** CHAPS (industry standard for conveyancing)
- **Treasury/wholesale:** CHAPS (market convention for certainty)
- **Standard urgent <£1M:** FPS (much cheaper, same speed)

---

### Technical Comparison: All UK Schemes

| Feature | FPS | CHAPS | Bacs |
|---------|-----|-------|------|
| **Speed** | 5-20 seconds | Same day | 3 working days |
| **Availability** | 24/7/365 | Business hours | Business days |
| **Max Amount** | £1M | Unlimited | Unlimited |
| **Cost** | £0.50-1.00 | £20-35 | £0.10-0.20 |
| **Settlement** | RTGS | RTGS | Net settlement |
| **ISO 20022** | pacs.008 | pacs.008 | pain.001 |
| **Volume** | 3B+/year | 70M/year | 6B+/year |
| **Best For** | Urgent single | High-value | Bulk/recurring |

---

## Key Architectural Insights

### When to Use Each Scheme

**Use FPS for:**
- GBP payments under £1M
- Urgent single payments
- Consumer transfers
- Real-time requirement
- 24/7 availability needed

**Use CHAPS for:**
- Payments over £1M (no choice)
- Property transactions (industry standard)
- High-value treasury operations
- Time-critical large payments during business hours
- When guaranteed same-day settlement required

**Use Bacs for:**
- Bulk payments (100+ transactions)
- Salary/payroll processing
- Direct Debits (only option in UK)
- Recurring payments
- Cost-sensitive high-volume
- Non-urgent payments

---

## Orchestrator Implementation Pattern
```python
def select_uk_payment_scheme(payment):
    """
    Decision logic for UK scheme selection
    """
    amount = payment['amount']
    payment_type = payment['type']
    
    # Direct Debit must use Bacs (only option)
    if payment_type == 'direct_debit':
        return 'BACS'
    
    # Bulk payments use Bacs for cost efficiency
    if payment_type == 'bulk':
        return 'BACS'
    
    # High-value must use CHAPS (FPS limit)
    if amount > 1000000:
        return 'CHAPS'
    
    # Property transactions use CHAPS for certainty
    if payment_type == 'property':
        return 'CHAPS'
    
    # Standard urgent payments use FPS
    return 'FPS'
```

---

**End of Bacs & CHAPS Deep-Dive**