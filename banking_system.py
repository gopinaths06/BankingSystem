from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, List, Optional
import random
import string
import hashlib

# Enums
class TransferType(Enum):
    SAME_BANK = "same_bank"
    DIFFERENT_BANK = "different_bank"

class TransactionStatus(Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class CardStatus(Enum):
    ACTIVE = "active"
    BLOCKED = "blocked"
    EXPIRED = "expired"
    CLOSED = "closed"

# Models
class FundTransfer:
    """Model for fund transfer"""
    
    def __init__(self, from_account: str, to_account: str, amount: float,
                 transfer_type: TransferType, description: str = "",
                 beneficiary_name: str = None, bank_name: str = None,
                 ifsc_code: str = None):
        self.from_account = from_account
        self.to_account = to_account
        self.amount = amount
        self.transfer_type = transfer_type
        self.description = description
        self.beneficiary_name = beneficiary_name
        self.bank_name = bank_name
        self.ifsc_code = ifsc_code
        self.timestamp = datetime.now()
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'from_account': self.from_account,
            'to_account': self.to_account,
            'amount': self.amount,
            'transfer_type': self.transfer_type.value,
            'description': self.description,
            'beneficiary_name': self.beneficiary_name,
            'bank_name': self.bank_name,
            'ifsc_code': self.ifsc_code,
            'timestamp': self.timestamp.isoformat()
        }

class TransactionResult:
    """Model for transaction result"""
    
    def __init__(self, transaction_id: str, status: TransactionStatus,
                 message: str, amount: float):
        self.transaction_id = transaction_id
        self.status = status
        self.message = message
        self.amount = amount
        self.timestamp = datetime.now()
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'transaction_id': self.transaction_id,
            'status': self.status.value,
            'message': self.message,
            'amount': self.amount,
            'timestamp': self.timestamp.isoformat()
        }
    
    def __str__(self) -> str:
        return (f"Transaction ID: {self.transaction_id}, "
                f"Status: {self.status.value}, "
                f"Amount: ${self.amount:.2f}, "
                f"Message: {self.message}")

class CreditCard:
    """Model for credit card"""
    
    def __init__(self, card_number: str, card_type: str, credit_limit: float,
                 available_balance: float, status: CardStatus):
        self.card_number = card_number
        self.card_type = card_type
        self.credit_limit = credit_limit
        self.available_balance = available_balance
        self.status = status
        self.expiry_date = datetime.now() + timedelta(days=1095)  # 3 years
    
    def mask_card_number(self) -> str:
        """Mask card number for display"""
        if len(self.card_number) <= 4:
            return self.card_number
        return f"**** **** **** {self.card_number[-4:]}"
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'card_number': self.mask_card_number(),
            'card_type': self.card_type,
            'credit_limit': self.credit_limit,
            'available_balance': self.available_balance,
            'status': self.status.value,
            'expiry_date': self.expiry_date.strftime('%m/%Y')
        }
    
    def __str__(self) -> str:
        return (f"{self.card_type} Card - {self.mask_card_number()}, "
                f"Limit: ${self.credit_limit:.2f}, "
                f"Available: ${self.available_balance:.2f}, "
                f"Status: {self.status.value}")

# Services
class BankingService:
    """Service for handling banking operations"""
    
    def __init__(self):
        self.transaction_log = []
    
    def process_transfer(self, transfer: FundTransfer) -> TransactionResult:
        """Process fund transfer"""
        try:
            # Validate transfer
            if not self._validate_transfer(transfer):
                return TransactionResult(
                    self._generate_transaction_id(),
                    TransactionStatus.FAILED,
                    "Transfer validation failed",
                    transfer.amount
                )
            
            # Check account balance
            if not self._check_balance(transfer.from_account, transfer.amount):
                return TransactionResult(
                    self._generate_transaction_id(),
                    TransactionStatus.FAILED,
                    "Insufficient balance",
                    transfer.amount
                )
            
            # Process based on transfer type
            if transfer.transfer_type == TransferType.SAME_BANK:
                return self._process_same_bank_transfer(transfer)
            else:
                return self._process_different_bank_transfer(transfer)
                
        except Exception as e:
            return TransactionResult(
                self._generate_transaction_id(),
                TransactionStatus.FAILED,
                f"Transfer failed: {str(e)}",
                transfer.amount
            )
    
    def _process_same_bank_transfer(self, transfer: FundTransfer) -> TransactionResult:
        """Process same bank transfer"""
        import time
        time.sleep(1)  # Simulate processing delay
        
        # Debit from source account
        self._debit_account(transfer.from_account, transfer.amount)
        
        # Credit to destination account
        self._credit_account(transfer.to_account, transfer.amount)
        
        transaction_id = self._generate_transaction_id()
        self._log_transaction(transaction_id, transfer)
        
        return TransactionResult(
            transaction_id,
            TransactionStatus.COMPLETED,
            "Transfer completed successfully",
            transfer.amount
        )
    
    def _process_different_bank_transfer(self, transfer: FundTransfer) -> TransactionResult:
        """Process different bank transfer"""
        import time
        time.sleep(2)  # Simulate longer processing delay
        
        # Validate beneficiary details
        if not self._validate_beneficiary(
            transfer.beneficiary_name,
            transfer.bank_name,
            transfer.ifsc_code
        ):
            return TransactionResult(
                self._generate_transaction_id(),
                TransactionStatus.FAILED,
                "Invalid beneficiary details",
                transfer.amount
            )
        
        # Debit from source account
        self._debit_account(transfer.from_account, transfer.amount)
        
        # Process through clearing system
        self._process_through_neft(transfer)
        
        transaction_id = self._generate_transaction_id()
        self._log_transaction(transaction_id, transfer)
        
        return TransactionResult(
            transaction_id,
            TransactionStatus.COMPLETED,
            "Transfer initiated successfully. Beneficiary will receive funds within 24 hours.",
            transfer.amount
        )
    
    def _validate_transfer(self, transfer: FundTransfer) -> bool:
        """Validate transfer details"""
        if transfer.amount <= 0:
            return False
        if not transfer.from_account or not transfer.to_account:
            return False
        return True
    
    def _validate_beneficiary(self, name: str, bank: str, ifsc: str) -> bool:
        """Validate beneficiary details"""
        return (name and len(name) > 0 and
                bank and len(bank) > 0 and
                ifsc and len(ifsc) >= 6)
    
    def _check_balance(self, account_number: str, amount: float) -> bool:
        """Check account balance (simulated)"""
        # In real app, query database for account balance
        return True  # Assume sufficient balance for demo
    
    def _debit_account(self, account_number: str, amount: float):
        """Debit account (simulated)"""
        print(f"Debiting ${amount:.2f} from account {account_number}")
        # In real app, update database
    
    def _credit_account(self, account_number: str, amount: float):
        """Credit account (simulated)"""
        print(f"Crediting ${amount:.2f} to account {account_number}")
        # In real app, update database
    
    def _process_through_neft(self, transfer: FundTransfer):
        """Process through NEFT/RTGS system (simulated)"""
        print("Processing through NEFT/RTGS system...")
        # In real app, integrate with banking network
    
    def _generate_transaction_id(self) -> str:
        """Generate unique transaction ID"""
        timestamp = int(datetime.now().timestamp() * 1000)
        random_suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        return f"TXN{timestamp}{random_suffix}"
    
    def _log_transaction(self, transaction_id: str, transfer: FundTransfer):
        """Log transaction"""
        log_entry = {
            'transaction_id': transaction_id,
            'transfer': transfer.to_dict(),
            'timestamp': datetime.now().isoformat()
        }
        self.transaction_log.append(log_entry)
        print(f"Transaction logged: {transaction_id}")
        # In real app, save to database with encryption

class CreditCardService:
    """Service for credit card operations"""
    
    def __init__(self):
        # Initialize with sample cards
        self.card_database = {
            '9876': CreditCard('9876', 'Platinum', 25000.00, 18500.00, CardStatus.ACTIVE),
            '5432': CreditCard('5432', 'Gold', 10000.00, 9200.00, CardStatus.ACTIVE)
        }
        self.action_log = []
    
    def get_card_by_number(self, card_number: str) -> Optional[CreditCard]:
        """Get card by number"""
        return self.card_database.get(card_number)
    
    def block_card(self, card_number: str, reason: str = "User requested") -> bool:
        """Block a credit card"""
        card = self.card_database.get(card_number)
        
        if card and card.status == CardStatus.ACTIVE:
            card.status = CardStatus.BLOCKED
            self._log_card_action(card_number, "BLOCKED", reason)
            self._send_notification(card_number, "Your card has been blocked")
            return True
        
        return False
    
    def unblock_card(self, card_number: str) -> bool:
        """Unblock a credit card"""
        card = self.card_database.get(card_number)
        
        if card and card.status == CardStatus.BLOCKED:
            card.status = CardStatus.ACTIVE
            self._log_card_action(card_number, "UNBLOCKED", "User requested")
            self._send_notification(card_number, "Your card has been unblocked")
            return True
        
        return False
    
    def get_card_details(self, card_number: str) -> Optional[Dict]:
        """Get detailed card information"""
        card = self.card_database.get(card_number)
        
        if not card:
            return None
        
        return card.to_dict()
    
    def get_statements(self, card_number: str, months: int = 3) -> List[Dict]:
        """Get card statements"""
        statements = []
        
        # Simulated statement data
        for i in range(months):
            month_date = datetime.now() - timedelta(days=30 * i)
            statement = {
                'month': month_date.strftime('%B %Y'),
                'statement_date': month_date.strftime('%Y-%m-%d'),
                'total_spent': 1000.0 + (i * 200),
                'minimum_due': 50.0 + (i * 10),
                'due_date': (month_date + timedelta(days=15)).strftime('%Y-%m-%d'),
                'transactions_count': random.randint(10, 50)
            }
            statements.append(statement)
        
        return statements
    
    def apply_for_card(self, applicant_name: str, card_type: str,
                      annual_income: float) -> Dict:
        """Apply for a new credit card"""
        # Validate application
        if annual_income < 20000:
            return {
                'status': 'rejected',
                'message': 'Application rejected: Minimum income requirement not met',
                'application_id': None
            }
        
        application_id = self._generate_application_id()
        
        # Process application (simulated)
        print(f"Processing card application for: {applicant_name}")
        print(f"Card Type: {card_type}")
        print(f"Application ID: {application_id}")
        
        return {
            'status': 'submitted',
            'message': 'Application submitted successfully',
            'application_id': application_id,
            'estimated_processing_days': '5-7 business days'
        }
    
    def _log_card_action(self, card_number: str, action: str, reason: str):
        """Log card action"""
        log_entry = {
            'card_number': card_number,
            'action': action,
            'reason': reason,
            'timestamp': datetime.now().isoformat()
        }
        self.action_log.append(log_entry)
        print(f"Card Action - Number: {card_number}, Action: {action}, Reason: {reason}")
    
    def _send_notification(self, card_number: str, message: str):
        """Send notification (simulated)"""
        print(f"Sending notification for card {card_number}: {message}")
        # In real app, send SMS/Email
    
    def _generate_application_id(self) -> str:
        """Generate application ID"""
        timestamp = int(datetime.now().timestamp())
        return f"APP{timestamp}"

# Example usage
if __name__ == "__main__":
    print("=== Banking System Demo ===\n")
    
    # Initialize services
    banking_service = BankingService()
    card_service = CreditCardService()
    
    # Example 1: Same bank transfer
    print("1. Processing Same Bank Transfer:")
    transfer1 = FundTransfer(
        from_account="savings123",
        to_account="checking456",
        amount=1500.00,
        transfer_type=TransferType.SAME_BANK,
        description="Monthly transfer"
    )
    result1 = banking_service.process_transfer(transfer1)
    print(result1)
    print()
    
    # Example 2: Different bank transfer
    print("2. Processing Different Bank Transfer:")
    transfer2 = FundTransfer(
        from_account="savings123",
        to_account="987654321",
        amount=2000.00,
        transfer_type=TransferType.DIFFERENT_BANK,
        description="Payment to vendor",
        beneficiary_name="John Doe",
        bank_name="ABC Bank",
        ifsc_code="ABCD0123456"
    )
    result2 = banking_service.process_transfer(transfer2)
    print(result2)
    print()
    
    # Example 3: Get card details
    print("3. Retrieving Card Details:")
    card_details = card_service.get_card_details("9876")
    print(f"Card Details: {card_details}")
    print()
    
    # Example 4: Block card
    print("4. Blocking Card:")
    blocked = card_service.block_card("9876", "Suspected fraud")
    print(f"Card blocked: {blocked}")
    print()
    
    # Example 5: Get statements
    print("5. Retrieving Card Statements:")
    statements = card_service.get_statements("5432", months=3)
    for statement in statements:
        print(f"Statement for {statement['month']}: "
              f"Spent ${statement['total_spent']:.2f}, "
              f"Due: ${statement['minimum_due']:.2f}")
    print()
    
    # Example 6: Apply for new card
    print("6. Applying for New Card:")
    application = card_service.apply_for_card(
        applicant_name="Jane Smith",
        card_type="Gold",
        annual_income=50000.00
    )
    print(f"Application Status: {application['status']}")
    print(f"Application ID: {application['application_id']}")
    print(f"Message: {application['message']}")