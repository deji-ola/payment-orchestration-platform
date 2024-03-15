"""
SEPA Instant Credit Transfer (SEPA-ICT) Message Validator
This validates payment messages for European instant payments
"""

import json
import re
from datetime import datetime
from typing import Dict, List, Tuple

class SEPAMessageValidator:
    """
    Validates SEPA Instant Credit Transfer messages
    
    Interview Knowledge:
    - SEPA covers 36 European countries
    - Max €100,000 per transaction
    - Settlement in under 10 seconds
    - Uses IBAN format (not account number + sort code)
    """
    
    # SEPA-ICT Rules
    MAX_AMOUNT = 100000  # €100,000 maximum
    MIN_AMOUNT = 0.01    # 1 cent minimum
    CURRENCY = "EUR"     # SEPA only supports Euros
    
    def __init__(self):
        """Initialize the validator"""
        self.validation_errors = []
    
    def validate_amount(self, amount: float, currency: str) -> bool:
        """
        Validate payment amount meets SEPA-ICT scheme rules
        
        Interview Tip: Note the difference - SEPA max is €100K vs FPS £1M!
        """
        # Check currency is EUR
        if currency != self.CURRENCY:
            self.validation_errors.append(
                f"Invalid currency: {currency}. SEPA-ICT only supports {self.CURRENCY}"
            )
            return False
        
        # Check amount is within SEPA limits
        if amount < self.MIN_AMOUNT:
            self.validation_errors.append(
                f"Amount €{amount} is below minimum of €{self.MIN_AMOUNT}"
            )
            return False
        
        if amount > self.MAX_AMOUNT:
            self.validation_errors.append(
                f"Amount €{amount} exceeds maximum of €{self.MAX_AMOUNT}"
            )
            return False
        
        return True
    
    def validate_iban(self, iban: str) -> bool:
        """
        Validate IBAN format
        
        Interview Knowledge:
        - IBAN format: 2 letter country code + 2 check digits + up to 30 chars
        - UK IBAN: GB + 2 digits + 4 char bank code + 6 digit sort code + 8 digit account
        - Example: GB29NWBK60161331926819
        """
        # Remove spaces and convert to uppercase
        clean_iban = iban.replace(" ", "").upper()
        
        # Basic format check: starts with 2 letters, then 2 digits
        if not re.match(r'^[A-Z]{2}[0-9]{2}[A-Z0-9]+$', clean_iban):
            self.validation_errors.append(
                f"Invalid IBAN format: {iban}. Must start with country code + check digits"
            )
            return False
        
        # Length check (15-34 characters for most European countries)
        if len(clean_iban) < 15 or len(clean_iban) > 34:
            self.validation_errors.append(
                f"Invalid IBAN length: {len(clean_iban)}. Must be 15-34 characters"
            )
            return False
        
        return True
    
    def validate_sepa_payment(self, payment_data: Dict) -> Tuple[bool, List[str]]:
        """
        Validate a complete SEPA-ICT payment message
        
        Interview Talking Point: "I designed validation logic for SEPA that 
        checked IBAN format and EUR amount limits before message creation"
        """
        # Clear previous errors
        self.validation_errors = []
        
        # Extract payment fields
        amount = payment_data.get('amount')
        currency = payment_data.get('currency')
        debtor_iban = payment_data.get('debtor_iban')
        creditor_iban = payment_data.get('creditor_iban')
        
        # Validate all required fields are present
        if not all([amount, currency, debtor_iban, creditor_iban]):
            self.validation_errors.append("Missing required payment fields")
            return False, self.validation_errors
        
        # Run validation checks
        amount_valid = self.validate_amount(float(amount), currency)
        debtor_valid = self.validate_iban(debtor_iban)
        creditor_valid = self.validate_iban(creditor_iban)
        
        # Payment is valid only if ALL checks pass
        is_valid = amount_valid and debtor_valid and creditor_valid
        
        return is_valid, self.validation_errors
    
    def create_iso20022_pacs008(self, payment_data: Dict) -> Dict:
        """
        Create ISO 20022 pacs.008 message for SEPA-ICT
        
        Interview Gold: Same message type (pacs.008) but IBAN instead of BBAN!
        """
        iso_message = {
            "Document": {
                "FIToFICstmrCdtTrf": {
                    # Group Header
                    "GrpHdr": {
                        "MsgId": f"SEPA{datetime.now().strftime('%Y%m%d%H%M%S')}",
                        "CreDtTm": datetime.now().isoformat(),
                        "NbOfTxs": "1",
                        "SttlmInf": {
                            "SttlmMtd": "INDA"  # INDA = Interbank Direct Account
                        }
                    },
                    # Credit Transfer Transaction Information
                    "CdtTrfTxInf": {
                        "PmtId": {
                            "EndToEndId": payment_data.get('reference', 'NOTPROVIDED'),
                            "TxId": f"SEPA{datetime.now().strftime('%Y%m%d%H%M%S')}"
                        },
                        # Settlement amount in EUR
                        "IntrBkSttlmAmt": {
                            "Ccy": "EUR",
                            "Amount": str(payment_data.get('amount'))
                        },
                        # Debtor with IBAN
                        "Dbtr": {
                            "Nm": payment_data.get('debtor_name', 'Unknown')
                        },
                        "DbtrAcct": {
                            "Id": {
                                "IBAN": payment_data.get('debtor_iban')
                            }
                        },
                        # Creditor with IBAN
                        "Cdtr": {
                            "Nm": payment_data.get('creditor_name', 'Unknown')
                        },
                        "CdtrAcct": {
                            "Id": {
                                "IBAN": payment_data.get('creditor_iban')
                            }
                        }
                    }
                }
            }
        }
        
        return iso_message

# Test function
def test_sepa_validator():
    """Test the SEPA validator with sample payments"""
    print("=" * 80)
    print("SEPA INSTANT CREDIT TRANSFER VALIDATOR - DEMONSTRATION")
    print("=" * 80)
    print()
    
    validator = SEPAMessageValidator()
    
    # TEST 1: Valid SEPA payment
    print("TEST 1: Valid SEPA-ICT Payment")
    print("-" * 80)
    
    valid_payment = {
        'amount': 5000.00,
        'currency': 'EUR',
        'debtor_name': 'Hans Mueller',
        'debtor_iban': 'DE89370400440532013000',
        'creditor_name': 'Marie Dubois',
        'creditor_iban': 'FR1420041010050500013M02606',
        'reference': 'Invoice EUR-2024-001'
    }
    
    is_valid, errors = validator.validate_sepa_payment(valid_payment)
    
    if is_valid:
        print("✅ SEPA Payment is VALID")
        print("\nGenerating ISO 20022 pacs.008 message for SEPA...")
        iso_message = validator.create_iso20022_pacs008(valid_payment)
        print(json.dumps(iso_message, indent=2))
    else:
        print("❌ Payment is INVALID")
        for error in errors:
            print(f"  - {error}")
    
    print("\n")
    
    # TEST 2: Invalid - exceeds SEPA limit
    print("TEST 2: Invalid SEPA Payment - Exceeds €100K Limit")
    print("-" * 80)
    
    invalid_payment = {
        'amount': 150000.00,  # €150K exceeds limit!
        'currency': 'EUR',
        'debtor_name': 'Hans Mueller',
        'debtor_iban': 'DE89370400440532013000',
        'creditor_name': 'Marie Dubois',
        'creditor_iban': 'FR1420041010050500013M02606',
        'reference': 'Large Payment'
    }
    
    is_valid, errors = validator.validate_sepa_payment(invalid_payment)
    
    if is_valid:
        print("✅ Payment is VALID")
    else:
        print("❌ Payment is INVALID - Errors found:")
        for error in errors:
            print(f"  - {error}")
    
    print("\n")
    
    # TEST 3: Invalid - wrong currency
    print("TEST 3: Invalid SEPA Payment - Wrong Currency")
    print("-" * 80)
    
    wrong_currency = {
        'amount': 5000.00,
        'currency': 'GBP',  # SEPA requires EUR!
        'debtor_name': 'Hans Mueller',
        'debtor_iban': 'DE89370400440532013000',
        'creditor_name': 'Marie Dubois',
        'creditor_iban': 'FR1420041010050500013M02606',
        'reference': 'Wrong Currency'
    }
    
    is_valid, errors = validator.validate_sepa_payment(wrong_currency)
    
    if is_valid:
        print("✅ Payment is VALID")
    else:
        print("❌ Payment is INVALID - Errors found:")
        for error in errors:
            print(f"  - {error}")
    
    print("\n" + "=" * 80)
    print("SEPA DEMONSTRATION COMPLETE")
    print("=" * 80)

if __name__ == "__main__":
    test_sepa_validator()
    