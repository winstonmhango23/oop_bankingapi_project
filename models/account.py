"""Account models for the banking system"""
import uuid
from typing import List, Dict, Optional, Union
from datetime import datetime
from enum import Enum
from models.base import BaseBankingModel
from decimal import Decimal


class AccountType(Enum):
    """Types of bank accounts"""
    SAVINGS = "savings"
    CHECKING = "checking"
    BUSINESS = "business"
    LOAN = "loan"


class TransactionType(Enum):
    """Types of transactions"""
    DEPOSIT = "deposit"
    WITHDRAWAL = "withdrawal"
    TRANSFER = "transfer"
    FEE = "fee"


class Transaction:
    """Transaction model representing a financial transaction"""
    
    def __init__(self, transaction_type: TransactionType, amount: Decimal, 
                 description: str, account_id: str, related_account_id: Optional[str] = None):
        self.id = str(uuid.uuid4())
        self.transaction_type = transaction_type
        self.amount = amount
        self.description = description
        self.account_id = account_id
        self.related_account_id = related_account_id
        self.timestamp = datetime.now()
        self.processed = False
    
    def process(self):
        """Mark transaction as processed"""
        self.processed = True
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "transaction_type": self.transaction_type.value,
            "amount": str(self.amount),
            "description": self.description,
            "account_id": self.account_id,
            "related_account_id": self.related_account_id,
            "timestamp": self.timestamp.isoformat(),
            "processed": self.processed
        }


class Account(BaseBankingModel):
    """Base account model"""
    
    def __init__(self, name: str, account_type: AccountType, customer_id: str, branch_id: str):
        super().__init__(name)
        self.account_type = account_type
        self.customer_id = customer_id
        self.branch_id = branch_id
        self.balance = Decimal('0.00')
        self.transactions: List[Transaction] = []
        self.is_active = True
        self.account_number = self._generate_account_number()
    
    def _generate_account_number(self) -> str:
        """Generate a unique account number"""
        # Simple account number generation - in real system this would be more complex
        import random
        return f"{random.randint(1000000000, 9999999999)}"
    
    def deposit(self, amount: Decimal, description: str = "Deposit") -> Transaction:
        """Deposit money into the account"""
        if not self.is_active:
            raise ValueError("Account is inactive")
        
        if amount <= 0:
            raise ValueError("Deposit amount must be positive")
        
        transaction = Transaction(
            transaction_type=TransactionType.DEPOSIT,
            amount=amount,
            description=description,
            account_id=self.id
        )
        
        self.balance += amount
        self.transactions.append(transaction)
        self.update_timestamp()
        transaction.process()
        
        return transaction
    
    def withdraw(self, amount: Decimal, description: str = "Withdrawal") -> Transaction:
        """Withdraw money from the account"""
        if not self.is_active:
            raise ValueError("Account is inactive")
        
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")
        
        if amount > self.balance:
            raise ValueError("Insufficient funds")
        
        transaction = Transaction(
            transaction_type=TransactionType.WITHDRAWAL,
            amount=amount,
            description=description,
            account_id=self.id
        )
        
        self.balance -= amount
        self.transactions.append(transaction)
        self.update_timestamp()
        transaction.process()
        
        return transaction
    
    def transfer(self, to_account: 'Account', amount: Decimal, description: str = "Transfer") -> Transaction:
        """Transfer money to another account"""
        if not self.is_active or not to_account.is_active:
            raise ValueError("One or both accounts are inactive")
        
        if amount <= 0:
            raise ValueError("Transfer amount must be positive")
        
        if amount > self.balance:
            raise ValueError("Insufficient funds")
        
        # Withdraw from this account
        withdrawal = self.withdraw(amount, f"Transfer out: {description}")
        
        # Deposit to the other account
        deposit = to_account.deposit(amount, f"Transfer in: {description}")
        
        # Create transfer transaction
        transaction = Transaction(
            transaction_type=TransactionType.TRANSFER,
            amount=amount,
            description=description,
            account_id=self.id,
            related_account_id=to_account.id
        )
        
        transaction.process()
        self.transactions.append(transaction)
        self.update_timestamp()
        
        return transaction
    
    def get_transaction_history(self, limit: Optional[int] = None) -> List[Transaction]:
        """Get transaction history, optionally limited to recent transactions"""
        if limit:
            return self.transactions[-limit:]
        return self.transactions.copy()
    
    def deactivate(self):
        """Deactivate the account"""
        self.is_active = False
        self.update_timestamp()
    
    def activate(self):
        """Activate the account"""
        self.is_active = True
        self.update_timestamp()
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "name": self.name,
            "account_type": self.account_type.value,
            "account_number": self.account_number,
            "customer_id": self.customer_id,
            "branch_id": self.branch_id,
            "balance": str(self.balance),
            "transactions": [t.to_dict() for t in self.transactions],
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }


class SavingsAccount(Account):
    """Savings account with interest"""
    
    def __init__(self, name: str, customer_id: str, branch_id: str, interest_rate: Decimal = Decimal('0.02')):
        super().__init__(name, AccountType.SAVINGS, customer_id, branch_id)
        self.interest_rate = interest_rate
        self.last_interest_payment = datetime.now()
    
    def apply_interest(self):
        """Apply interest to the account"""
        interest_amount = self.balance * self.interest_rate
        transaction = Transaction(
            transaction_type=TransactionType.DEPOSIT,
            amount=interest_amount,
            description=f"Interest payment at {self.interest_rate*100}%",
            account_id=self.id
        )
        
        self.balance += interest_amount
        self.transactions.append(transaction)
        self.last_interest_payment = datetime.now()
        self.update_timestamp()
        transaction.process()
        
        return transaction
    
    def to_dict(self) -> Dict:
        data = super().to_dict()
        data.update({
            "interest_rate": str(self.interest_rate),
            "last_interest_payment": self.last_interest_payment.isoformat()
        })
        return data


class CheckingAccount(Account):
    """Checking account with overdraft protection"""
    
    def __init__(self, name: str, customer_id: str, branch_id: str, overdraft_limit: Decimal = Decimal('0.00')):
        super().__init__(name, AccountType.CHECKING, customer_id, branch_id)
        self.overdraft_limit = overdraft_limit
    
    def withdraw(self, amount: Decimal, description: str = "Withdrawal") -> Transaction:
        """Withdraw money with overdraft protection"""
        if not self.is_active:
            raise ValueError("Account is inactive")
        
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")
        
        # Check if withdrawal is within balance + overdraft limit
        available_funds = self.balance + self.overdraft_limit
        if amount > available_funds:
            raise ValueError("Insufficient funds, even with overdraft")
        
        transaction = Transaction(
            transaction_type=TransactionType.WITHDRAWAL,
            amount=amount,
            description=description,
            account_id=self.id
        )
        
        self.balance -= amount
        self.transactions.append(transaction)
        self.update_timestamp()
        transaction.process()
        
        return transaction
    
    def to_dict(self) -> Dict:
        data = super().to_dict()
        data.update({
            "overdraft_limit": str(self.overdraft_limit)
        })
        return data


class BusinessAccount(Account):
    """Business account with additional features"""
    
    def __init__(self, name: str, customer_id: str, branch_id: str, tax_id: str):
        super().__init__(name, AccountType.BUSINESS, customer_id, branch_id)
        self.tax_id = tax_id
        self.authorized_users: List[str] = []  # User IDs authorized to access account
    
    def add_authorized_user(self, user_id: str):
        """Add an authorized user to the account"""
        if user_id not in self.authorized_users:
            self.authorized_users.append(user_id)
            self.update_timestamp()
    
    def remove_authorized_user(self, user_id: str):
        """Remove an authorized user from the account"""
        if user_id in self.authorized_users:
            self.authorized_users.remove(user_id)
            self.update_timestamp()
    
    def to_dict(self) -> Dict:
        data = super().to_dict()
        data.update({
            "tax_id": self.tax_id,
            "authorized_users": self.authorized_users
        })
        return data