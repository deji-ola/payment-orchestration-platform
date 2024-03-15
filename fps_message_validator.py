"""
FPS (Faster Payments Service) Message Validator
This validates payment messages for UK Faster Payments
"""

import json
from datetime import datetime
from typing import Dict, List, Tuple

class FPSMessageValidator:
    """
    Validates Faster Payments Service (FPS) messages
    This is what banks use to check if a payment is valid before sending
    """
    
    # FPS Rules - these are the actual UK payment scheme rules
    MAX_AMOUNT = 1000000  # £1 million maximum per FPS payment
    MIN_AMOUNT = 0.01     # 1 pence minimum
    CURRENCY = "GBP"      # FPS only supports British Pounds
    
    def __init__(self):
        """Initialize the validator"""
        self.validation_errors = []
    
    def validate_amount(self, amount: float, currency: str) -> bool:
        """
        Validate payment amount meets FPS scheme rules
        
        Interview Tip: Santander will ask about scheme-specific limits!
        """
        # Check currency is correct
        if currency != self.CURRENCY:
            self.validation_errors.append(
                f"Invalid currency: {currency}. FPS only supports {self.CURRENCY}"
            )
            return False
        
        # Check amount is within FPS limits
        if amount < self.MIN_AMOUNT:
            self.validation_errors.append(
                f"Amount £{amount} is below minimum of £{self.MIN_AMOUNT}"
            )
            return False
        
        if amount > self.MAX_AMOUNT:
            self.validation_errors.append(
                f"Amount £{amount} exceeds maximum of £{self.MAX_AMOUNT}"
            )
            return False
        
        return True
    
    def validate_account_details(self, account_number: str, sort_code: str) -> bool:
        """
        Validate UK bank account details
        
        Interview Knowledge:
        - UK account numbers are 8 digits
        - UK sort codes are 6 digits (format: XX-XX-XX)
        """
        # Validate account number (8 digits)
        if not account_number or len(account_number) != 8:
            self.validation_errors.append(
                f"Invalid account number: must be 8 digits, got {len(account_number) if account_number else 0}"
            )
            return False
        
        if not account_number.isdigit():
            self.validation_errors.append(
                "Account number must contain only digits"
            )
            return False
        
        # Validate sort code (6 digits, may have hyphens)
        clean_sort_code = sort_code.replace("-", "").replace(" ", "")
        
        if len(clean_sort_code) != 6:
            self.validation_errors.append(
                f"Invalid sort code: must be 6 digits, got {len(clean_sort_code)}"
            )
            return False
        
        if not clean_sort_code.isdigit():
            self.validation_errors.append(
                "Sort code must contain only digits"
            )
            return False
        
        return True
    
    def validate_fps_payment(self, payment_data: Dict) -> Tuple[bool, List[str]]:
        """
        Validate a complete FPS payment message
        
        This simulates what happens in the orchestration layer
        Interview Talking Point: "At Metro Bank, I designed validation 
        logic that checked payments against scheme rules before submission"
        """
        # Clear previous errors
        self.validation_errors = []
        
        # Extract payment fields
        amount = payment_data.get('amount')
        currency = payment_data.get('currency')
        debtor_account = payment_data.get('debtor_account_number')
        debtor_sort_code = payment_data.get('debtor_sort_code')
        creditor_account = payment_data.get('creditor_account_number')
        creditor_sort_code = payment_data.get('creditor_sort_code')
        
        # Validate all required fields are present
        if not all([amount, currency, debtor_account, debtor_sort_code, 
                    creditor_account, creditor_sort_code]):
            self.validation_errors.append("Missing required payment fields")
            return False, self.validation_errors
        
        # Run validation checks
        amount_valid = self.validate_amount(float(amount), currency)
        debtor_valid = self.validate_account_details(debtor_account, debtor_sort_code)
        creditor_valid = self.validate_account_details(creditor_account, creditor_sort_code)
        
        # Payment is valid only if ALL checks pass
        is_valid = amount_valid and debtor_valid and creditor_valid
        
        return is_valid, self.validation_errors
    
    def create_iso20022_pacs008(self, payment_data: Dict) -> Dict:
        """
        Create ISO 20022 pacs.008 message structure
        
        INTERVIEW GOLD: This is the EXACT message format used by FPS!
        Santander WILL ask you about ISO 20022 structure
        
        pacs.008 = Financial Institution to Financial Institution Customer Credit Transfer
        """
        iso_message = {
            "Document": {
                "FIToFICstmrCdtTrf": {
                    # Group Header - Message metadata
                    "GrpHdr": {
                        "MsgId": f"MSG{datetime.now().strftime('%Y%m%d%H%M%S')}",
                        "CreDtTm": datetime.now().isoformat(),
                        "NbOfTxs": "1",
                        "SttlmInf": {
                            "SttlmMtd": "CLRG"
                        }
                    },
                    # Credit Transfer Transaction Information
                    "CdtTrfTxInf": {
                        "PmtId": {
                            "EndToEndId": payment_data.get('reference', 'NOTPROVIDED'),
                            "TxId": f"TXN{datetime.now().strftime('%Y%m%d%H%M%S')}"
                        },
                        # Settlement amount
                        "IntrBkSttlmAmt": {
                            "Ccy": payment_data.get('currency'),
                            "Amount": str(payment_data.get('amount'))
                        },
                        # Debtor (sender) details
                        "Dbtr": {
                            "Nm": payment_data.get('debtor_name', 'Unknown')
                        },
                        "DbtrAcct": {
                            "Id": {
                                "Othr": {
                                    "Id": payment_data.get('debtor_account_number'),
                                    "SchmeNm": {
                                        "Cd": "BBAN"
                                    }
                                }
                            }
                        },
                        "DbtrAgt": {
                            "FinInstnId": {
                                "ClrSysMmbId": {
                                    "MmbId": payment_data.get('debtor_sort_code')
                                }
                            }
                        },
                        # Creditor (receiver) details
                        "Cdtr": {
                            "Nm": payment_data.get('creditor_name', 'Unknown')
                        },
                        "CdtrAcct": {
                            "Id": {
                                "Othr": {
                                    "Id": payment_data.get('creditor_account_number'),
                                    "SchmeNm": {
                                        "Cd": "BBAN"
                                    }
                                }
                            }
                        },
                        "CdtrAgt": {
                            "FinInstnId": {
                                "ClrSysMmbId": {
                                    "MmbId": payment_data.get('creditor_sort_code')
                                }
                            }
                        }
                    }
                }
            }
        }
        
        return iso_message

# Test function
def test_fps_validator():
    """
    Test the FPS validator with sample payments
    """
    print("=" * 80)
    print("FPS PAYMENT VALIDATOR - DEMONSTRATION")
    print("=" * 80)
    print()
    
    validator = FPSMessageValidator()
    
    # TEST 1: Valid FPS payment
    print("TEST 1: Valid FPS Payment")
    print("-" * 80)
    
    valid_payment = {
        'amount': 1500.00,
        'currency': 'GBP',
        'debtor_name': 'John Smith',
        'debtor_account_number': '12345678',
        'debtor_sort_code': '40-47-84',
        'creditor_name': 'Jane Doe',
        'creditor_account_number': '87654321',
        'creditor_sort_code': '20-00-00',
        'reference': 'Invoice Payment'
    }
    
    is_valid, errors = validator.validate_fps_payment(valid_payment)
    
    if is_valid:
        print("✅ Payment is VALID")
        print("\nGenerating ISO 20022 pacs.008 message...")
        iso_message = validator.create_iso20022_pacs008(valid_payment)
        print(json.dumps(iso_message, indent=2))
    else:
        print("❌ Payment is INVALID")
        for error in errors:
            print(f"  - {error}")
    
    print("\n")
    
    # TEST 2: Invalid payment - amount too high
    print("TEST 2: Invalid Payment - Exceeds FPS Limit")
    print("-" * 80)
    
    invalid_payment = {
        'amount': 2000000.00,
        'currency': 'GBP',
        'debtor_name': 'John Smith',
        'debtor_account_number': '12345678',
        'debtor_sort_code': '40-47-84',
        'creditor_name': 'Jane Doe',
        'creditor_account_number': '87654321',
        'creditor_sort_code': '20-00-00',
        'reference': 'Large Payment'
    }
    
    is_valid, errors = validator.validate_fps_payment(invalid_payment)
    
    if is_valid:
        print("✅ Payment is VALID")
    else:
        print("❌ Payment is INVALID - Errors found:")
        for error in errors:
            print(f"  - {error}")
    
    print("\n")
    
    # TEST 3: Invalid payment - wrong currency
    print("TEST 3: Invalid Payment - Wrong Currency")
    print("-" * 80)
    
    wrong_currency = {
        'amount': 1500.00,
        'currency': 'EUR',
        'debtor_name': 'John Smith',
        'debtor_account_number': '12345678',
        'debtor_sort_code': '40-47-84',
        'creditor_name': 'Jane Doe',
        'creditor_account_number': '87654321',
        'creditor_sort_code': '20-00-00',
        'reference': 'Euro Payment'
    }
    
    is_valid, errors = validator.validate_fps_payment(wrong_currency)
    
    if is_valid:
        print("✅ Payment is VALID")
    else:
        print("❌ Payment is INVALID - Errors found:")
        for error in errors:
            print(f"  - {error}")
    
    print("\n" + "=" * 80)
    print("DEMONSTRATION COMPLETE")
    print("=" * 80)

if __name__ == "__main__":
    test_fps_validator()