"""
Payment Orchestration Layer
Routes payments to the correct scheme based on business rules

This is EXACTLY what Santander needs for PagoNxt migration!
"""

import json
from fps_message_validator import FPSMessageValidator
from sepa_message_validator import SEPAMessageValidator
from datetime import datetime
from typing import Dict, Tuple

class PaymentOrchestrator:
    """
    Payment Orchestration Engine
    
    Interview Talking Point:
    "At Metro Bank, I designed the orchestration layer that determined 
    which payment scheme to use based on currency, amount, and destination"
    
    Routing Rules:
    - GBP domestic → FPS (if ≤£1M) or CHAPS (if >£1M)
    - EUR cross-border → SEPA-ICT (if ≤€100K)
    - Bulk/non-urgent → Bacs
    """
    
    def __init__(self):
        """Initialize orchestrator with scheme validators"""
        self.fps_validator = FPSMessageValidator()
        self.sepa_validator = SEPAMessageValidator()
        self.routing_decisions = []
    
    def determine_payment_scheme(self, payment_data: Dict) -> str:
        """
        Determine which payment scheme to use
        
        This is the core orchestration logic!
        
        Business Rules:
        1. EUR currency → SEPA
        2. GBP + amount ≤ £1M → FPS
        3. GBP + amount > £1M → CHAPS (high value)
        4. Bulk payments → Bacs
        """
        currency = payment_data.get('currency')
        amount = float(payment_data.get('amount', 0))
        payment_type = payment_data.get('type', 'single')  # single or bulk
        
        # Rule 1: EUR payments go to SEPA
        if currency == 'EUR':
            if amount <= 100000:
                return 'SEPA-ICT'
            else:
                return 'SEPA-CT'  # Regular SEPA for amounts > €100K
        
        # Rule 2: GBP payments
        if currency == 'GBP':
            # Bulk payments go to Bacs
            if payment_type == 'bulk':
                return 'BACS'
            
            # High value (>£1M) goes to CHAPS
            if amount > 1000000:
                return 'CHAPS'
            
            # Standard payments go to FPS
            return 'FPS'
        
        # Default: unsupported currency
        return 'UNSUPPORTED'
    
    def orchestrate_payment(self, payment_data: Dict) -> Dict:
        """
        Main orchestration function
        
        Interview Story:
        "The orchestrator receives a payment request, applies business rules 
        to select the appropriate scheme, validates against scheme rules, 
        transforms to ISO 20022, and routes to the correct gateway"
        
        Returns:
        {
            'success': bool,
            'scheme': str,
            'iso_message': dict or None,
            'errors': list,
            'routing_decision': str
        }
        """
        result = {
            'success': False,
            'scheme': None,
            'iso_message': None,
            'errors': [],
            'routing_decision': None,
            'timestamp': datetime.now().isoformat()
        }
        
        # Step 1: Determine which scheme to use
        scheme = self.determine_payment_scheme(payment_data)
        result['scheme'] = scheme
        
        # Step 2: Validate and process based on scheme
        if scheme == 'FPS':
            # Validate FPS payment
            is_valid, errors = self.fps_validator.validate_fps_payment(payment_data)
            
            if is_valid:
                # Create ISO 20022 message
                iso_message = self.fps_validator.create_iso20022_pacs008(payment_data)
                result['success'] = True
                result['iso_message'] = iso_message
                result['routing_decision'] = f"Routed to FPS: GBP payment ≤£1M, real-time settlement"
            else:
                result['errors'] = errors
                result['routing_decision'] = f"FPS validation failed"
        
        elif scheme == 'SEPA-ICT':
            # Validate SEPA payment
            is_valid, errors = self.sepa_validator.validate_sepa_payment(payment_data)
            
            if is_valid:
                # Create ISO 20022 message
                iso_message = self.sepa_validator.create_iso20022_pacs008(payment_data)
                result['success'] = True
                result['iso_message'] = iso_message
                result['routing_decision'] = f"Routed to SEPA-ICT: EUR payment ≤€100K, instant settlement"
            else:
                result['errors'] = errors
                result['routing_decision'] = f"SEPA validation failed"
        
        elif scheme == 'CHAPS':
            result['routing_decision'] = f"Would route to CHAPS: High-value GBP payment >£1M (CHAPS validator not implemented in demo)"
            result['errors'].append("CHAPS processing not implemented in this demo")
        
        elif scheme == 'BACS':
            result['routing_decision'] = f"Would route to Bacs: Bulk GBP payment (Bacs validator not implemented in demo)"
            result['errors'].append("Bacs processing not implemented in this demo")
        
        else:
            result['routing_decision'] = f"Unsupported currency or payment type"
            result['errors'].append(f"Cannot process {payment_data.get('currency')} payments")
        
        return result

# Test function
def test_orchestrator():
    """
    Test the payment orchestrator with different scenarios
    
    This demonstrates multi-scheme routing!
    """
    print("=" * 80)
    print("PAYMENT ORCHESTRATION ENGINE - DEMONSTRATION")
    print("=" * 80)
    print()
    
    orchestrator = PaymentOrchestrator()
    
    # TEST 1: GBP payment → should route to FPS
    print("TEST 1: GBP Payment £5,000 → Expecting FPS")
    print("-" * 80)
    
    gbp_payment = {
        'amount': 5000.00,
        'currency': 'GBP',
        'type': 'single',
        'debtor_name': 'Alice Johnson',
        'debtor_account_number': '12345678',
        'debtor_sort_code': '40-47-84',
        'creditor_name': 'Bob Williams',
        'creditor_account_number': '87654321',
        'creditor_sort_code': '20-00-00',
        'reference': 'Payment to supplier'
    }
    
    result = orchestrator.orchestrate_payment(gbp_payment)
    
    print(f"✓ Scheme Selected: {result['scheme']}")
    print(f"✓ Routing Decision: {result['routing_decision']}")
    print(f"✓ Success: {result['success']}")
    if result['errors']:
        print(f"✗ Errors: {result['errors']}")
    print()
    
    # TEST 2: EUR payment → should route to SEPA
    print("TEST 2: EUR Payment €10,000 → Expecting SEPA-ICT")
    print("-" * 80)
    
    eur_payment = {
        'amount': 10000.00,
        'currency': 'EUR',
        'type': 'single',
        'debtor_name': 'Hans Mueller',
        'debtor_iban': 'DE89370400440532013000',
        'creditor_name': 'Marie Dubois',
        'creditor_iban': 'FR1420041010050500013M02606',
        'reference': 'Cross-border payment'
    }
    
    result = orchestrator.orchestrate_payment(eur_payment)
    
    print(f"✓ Scheme Selected: {result['scheme']}")
    print(f"✓ Routing Decision: {result['routing_decision']}")
    print(f"✓ Success: {result['success']}")
    if result['errors']:
        print(f"✗ Errors: {result['errors']}")
    print()
    
    # TEST 3: High-value GBP → should route to CHAPS
    print("TEST 3: GBP Payment £2,000,000 → Expecting CHAPS")
    print("-" * 80)
    
    high_value = {
        'amount': 2000000.00,
        'currency': 'GBP',
        'type': 'single',
        'debtor_name': 'Corporate Ltd',
        'debtor_account_number': '12345678',
        'debtor_sort_code': '40-47-84',
        'creditor_name': 'Property Vendor',
        'creditor_account_number': '87654321',
        'creditor_sort_code': '20-00-00',
        'reference': 'Property purchase'
    }
    
    result = orchestrator.orchestrate_payment(high_value)
    
    print(f"✓ Scheme Selected: {result['scheme']}")
    print(f"✓ Routing Decision: {result['routing_decision']}")
    print(f"✓ Success: {result['success']}")
    if result['errors']:
        print(f"⚠ Errors: {result['errors']}")
    print()
    
    # TEST 4: Bulk GBP → should route to Bacs
    print("TEST 4: Bulk GBP Payments → Expecting Bacs")
    print("-" * 80)
    
    bulk_payment = {
        'amount': 500.00,
        'currency': 'GBP',
        'type': 'bulk',
        'debtor_name': 'Payroll Company',
        'debtor_account_number': '12345678',
        'debtor_sort_code': '40-47-84',
        'creditor_name': 'Employee 001',
        'creditor_account_number': '87654321',
        'creditor_sort_code': '20-00-00',
        'reference': 'Salary payment'
    }
    
    result = orchestrator.orchestrate_payment(bulk_payment)
    
    print(f"✓ Scheme Selected: {result['scheme']}")
    print(f"✓ Routing Decision: {result['routing_decision']}")
    print(f"✓ Success: {result['success']}")
    if result['errors']:
        print(f"⚠ Errors: {result['errors']}")
    print()
    
    print("=" * 80)
    print("ORCHESTRATION DEMONSTRATION COMPLETE")
    print("=" * 80)

if __name__ == "__main__":
    test_orchestrator()
    