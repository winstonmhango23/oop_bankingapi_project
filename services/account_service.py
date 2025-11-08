"""Account service for managing accounts"""
from typing import Dict, List, Optional, Union
from decimal import Decimal
from models.account import Account, SavingsAccount, CheckingAccount, BusinessAccount, AccountType
from models.customer import Customer


class AccountService:
    """Service for managing accounts"""
    
    def __init__(self):
        self.accounts: Dict[str, Account] = {}
    
    def create_account(self, account_type: AccountType, name: str, customer_id: str, 
                      branch_id: str, **kwargs) -> Account:
        """Create a new account"""
        if account_type == AccountType.SAVINGS:
            interest_rate = kwargs.get('interest_rate', Decimal('0.02'))
            account = SavingsAccount(name, customer_id, branch_id, interest_rate)
        elif account_type == AccountType.CHECKING:
            overdraft_limit = kwargs.get('overdraft_limit', Decimal('0.00'))
            account = CheckingAccount(name, customer_id, branch_id, overdraft_limit)
        elif account_type == AccountType.BUSINESS:
            tax_id = kwargs.get('tax_id')
            if not tax_id:
                raise ValueError("Tax ID is required for business accounts")
            account = BusinessAccount(name, customer_id, branch_id, tax_id)
        else:
            account = Account(name, account_type, customer_id, branch_id)
        
        self.accounts[account.id] = account
        return account
    
    def get_account(self, account_id: str) -> Optional[Account]:
        """Get an account by ID"""
        return self.accounts.get(account_id)
    
    def list_accounts(self) -> List[Account]:
        """List all accounts"""
        return list(self.accounts.values())
    
    def list_accounts_by_customer(self, customer_id: str) -> List[Account]:
        """List all accounts for a customer"""
        return [account for account in self.accounts.values() 
                if account.customer_id == customer_id]
    
    def list_accounts_by_branch(self, branch_id: str) -> List[Account]:
        """List all accounts for a branch"""
        return [account for account in self.accounts.values() 
                if account.branch_id == branch_id]
    
    def deposit(self, account_id: str, amount: Decimal, description: str = "Deposit") -> bool:
        """Deposit money into an account"""
        account = self.get_account(account_id)
        if not account:
            return False
        
        try:
            account.deposit(amount, description)
            return True
        except ValueError:
            return False
    
    def withdraw(self, account_id: str, amount: Decimal, description: str = "Withdrawal") -> bool:
        """Withdraw money from an account"""
        account = self.get_account(account_id)
        if not account:
            return False
        
        try:
            account.withdraw(amount, description)
            return True
        except ValueError:
            return False
    
    def transfer(self, from_account_id: str, to_account_id: str, amount: Decimal, 
                description: str = "Transfer") -> bool:
        """Transfer money between accounts"""
        from_account = self.get_account(from_account_id)
        to_account = self.get_account(to_account_id)
        
        if not from_account or not to_account:
            return False
        
        try:
            from_account.transfer(to_account, amount, description)
            return True
        except ValueError:
            return False
    
    def apply_interest(self, account_id: str) -> bool:
        """Apply interest to a savings account"""
        account = self.get_account(account_id)
        if not account or not isinstance(account, SavingsAccount):
            return False
        
        try:
            account.apply_interest()
            return True
        except ValueError:
            return False
    
    def deactivate_account(self, account_id: str) -> bool:
        """Deactivate an account"""
        account = self.get_account(account_id)
        if not account:
            return False
        
        account.deactivate()
        return True
    
    def activate_account(self, account_id: str) -> bool:
        """Activate an account"""
        account = self.get_account(account_id)
        if not account:
            return False
        
        account.activate()
        return True
    
    def get_account_balance(self, account_id: str) -> Optional[Decimal]:
        """Get account balance"""
        account = self.get_account(account_id)
        if not account:
            return None
        return account.balance