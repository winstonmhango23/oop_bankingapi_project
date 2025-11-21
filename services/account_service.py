"""Account service for managing accounts"""
from typing import Dict, List, Optional, Union
from decimal import Decimal
from models.account import Account, SavingsAccount, CheckingAccount, BusinessAccount, AccountType
from models.customer import Customer
from database.repository import AccountRepository
from database.factory import get_database


class AccountService:
    """Service for managing accounts"""
    
    def __init__(self):
        self.accounts: Dict[str, Account] = {}
        self.repository: Optional[AccountRepository] = None
    
    async def initialize(self):
        """Initialize the service with database connection"""
        database = await get_database()
        self.repository = AccountRepository(database)
    
    async def create_account(self, account_type: AccountType, name: str, customer_id: str, 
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
        
        # Save to database if repository is available
        if self.repository:
            await self.repository.create(account)
        
        self.accounts[account.id] = account
        return account
    
    async def get_account(self, account_id: str) -> Optional[Account]:
        """Get an account by ID"""
        # Check in-memory cache first
        if account_id in self.accounts:
            return self.accounts[account_id]
        
        # If not in cache and repository is available, fetch from database
        if self.repository:
            account_data = await self.repository.get(account_id)
            if account_data:
                # Reconstruct Account object from data
                account_type = AccountType(account_data['account_type'])
                customer_id = account_data['customer_id']
                branch_id = account_data['branch_id']
                
                if account_type == AccountType.SAVINGS:
                    interest_rate = Decimal(account_data['interest_rate'])
                    account = SavingsAccount(account_data['name'], customer_id, branch_id, interest_rate)
                elif account_type == AccountType.CHECKING:
                    overdraft_limit = Decimal(account_data['overdraft_limit'])
                    account = CheckingAccount(account_data['name'], customer_id, branch_id, overdraft_limit)
                elif account_type == AccountType.BUSINESS:
                    tax_id = account_data['tax_id']
                    account = BusinessAccount(account_data['name'], customer_id, branch_id, tax_id)
                else:
                    account = Account(account_data['name'], account_type, customer_id, branch_id)
                
                account.id = account_data['id']
                account.balance = Decimal(account_data['balance'])
                # Add to cache
                self.accounts[account_id] = account
                return account
        
        return None
    
    async def list_accounts(self) -> List[Account]:
        """List all accounts"""
        # If repository is available, fetch from database
        if self.repository:
            accounts_data = await self.repository.list()
            accounts = []
            for account_data in accounts_data:
                account_id = account_data['id']
                # Check cache first
                if account_id in self.accounts:
                    accounts.append(self.accounts[account_id])
                else:
                    # Reconstruct Account object from data
                    account_type = AccountType(account_data['account_type'])
                    customer_id = account_data['customer_id']
                    branch_id = account_data['branch_id']
                    
                    if account_type == AccountType.SAVINGS:
                        interest_rate = Decimal(account_data['interest_rate'])
                        account = SavingsAccount(account_data['name'], customer_id, branch_id, interest_rate)
                    elif account_type == AccountType.CHECKING:
                        overdraft_limit = Decimal(account_data['overdraft_limit'])
                        account = CheckingAccount(account_data['name'], customer_id, branch_id, overdraft_limit)
                    elif account_type == AccountType.BUSINESS:
                        tax_id = account_data['tax_id']
                        account = BusinessAccount(account_data['name'], customer_id, branch_id, tax_id)
                    else:
                        account = Account(account_data['name'], account_type, customer_id, branch_id)
                    
                    account.id = account_data['id']
                    account.balance = Decimal(account_data['balance'])
                    # Add to cache
                    self.accounts[account_id] = account
                    accounts.append(account)
            return accounts
        
        # Fallback to in-memory storage
        return list(self.accounts.values())
    
    async def list_accounts_by_customer(self, customer_id: str) -> List[Account]:
        """List all accounts for a customer"""
        # If repository is available, fetch from database
        if self.repository:
            accounts_data = await self.repository.list_by_customer(customer_id)
            accounts = []
            for account_data in accounts_data:
                account_id = account_data['id']
                # Check cache first
                if account_id in self.accounts:
                    accounts.append(self.accounts[account_id])
                else:
                    # Reconstruct Account object from data
                    account_type = AccountType(account_data['account_type'])
                    branch_id = account_data['branch_id']
                    
                    if account_type == AccountType.SAVINGS:
                        interest_rate = Decimal(account_data['interest_rate'])
                        account = SavingsAccount(account_data['name'], customer_id, branch_id, interest_rate)
                    elif account_type == AccountType.CHECKING:
                        overdraft_limit = Decimal(account_data['overdraft_limit'])
                        account = CheckingAccount(account_data['name'], customer_id, branch_id, overdraft_limit)
                    elif account_type == AccountType.BUSINESS:
                        tax_id = account_data['tax_id']
                        account = BusinessAccount(account_data['name'], customer_id, branch_id, tax_id)
                    else:
                        account = Account(account_data['name'], account_type, customer_id, branch_id)
                    
                    account.id = account_data['id']
                    account.balance = Decimal(account_data['balance'])
                    # Add to cache
                    self.accounts[account_id] = account
                    accounts.append(account)
            return accounts
        
        # Fallback to in-memory storage
        return [account for account in self.accounts.values() 
                if account.customer_id == customer_id]
    
    async def list_accounts_by_branch(self, branch_id: str) -> List[Account]:
        """List all accounts for a branch"""
        # If repository is available, fetch from database
        if self.repository:
            accounts_data = await self.repository.list_by_branch(branch_id)
            accounts = []
            for account_data in accounts_data:
                account_id = account_data['id']
                # Check cache first
                if account_id in self.accounts:
                    accounts.append(self.accounts[account_id])
                else:
                    # Reconstruct Account object from data
                    account_type = AccountType(account_data['account_type'])
                    customer_id = account_data['customer_id']
                    
                    if account_type == AccountType.SAVINGS:
                        interest_rate = Decimal(account_data['interest_rate'])
                        account = SavingsAccount(account_data['name'], customer_id, branch_id, interest_rate)
                    elif account_type == AccountType.CHECKING:
                        overdraft_limit = Decimal(account_data['overdraft_limit'])
                        account = CheckingAccount(account_data['name'], customer_id, branch_id, overdraft_limit)
                    elif account_type == AccountType.BUSINESS:
                        tax_id = account_data['tax_id']
                        account = BusinessAccount(account_data['name'], customer_id, branch_id, tax_id)
                    else:
                        account = Account(account_data['name'], account_type, customer_id, branch_id)
                    
                    account.id = account_data['id']
                    account.balance = Decimal(account_data['balance'])
                    # Add to cache
                    self.accounts[account_id] = account
                    accounts.append(account)
            return accounts
        
        # Fallback to in-memory storage
        return [account for account in self.accounts.values() 
                if account.branch_id == branch_id]
    
    async def deposit(self, account_id: str, amount: Decimal, description: str = "Deposit") -> bool:
        """Deposit money into an account"""
        account = await self.get_account(account_id)
        if not account:
            return False
        
        try:
            account.deposit(amount, description)
            
            # Update in database if repository is available
            if self.repository:
                await self.repository.update(account_id, account.to_dict())
            
            return True
        except ValueError:
            return False
    
    async def withdraw(self, account_id: str, amount: Decimal, description: str = "Withdrawal") -> bool:
        """Withdraw money from an account"""
        account = await self.get_account(account_id)
        if not account:
            return False
        
        try:
            account.withdraw(amount, description)
            
            # Update in database if repository is available
            if self.repository:
                await self.repository.update(account_id, account.to_dict())
            
            return True
        except ValueError:
            return False
    
    async def transfer(self, from_account_id: str, to_account_id: str, amount: Decimal, 
                description: str = "Transfer") -> bool:
        """Transfer money between accounts"""
        from_account = await self.get_account(from_account_id)
        to_account = await self.get_account(to_account_id)
        
        if not from_account or not to_account:
            return False
        
        try:
            from_account.transfer(to_account, amount, description)
            
            # Update both accounts in database if repository is available
            if self.repository:
                await self.repository.update(from_account_id, from_account.to_dict())
                await self.repository.update(to_account_id, to_account.to_dict())
            
            return True
        except ValueError:
            return False
    
    async def apply_interest(self, account_id: str) -> bool:
        """Apply interest to a savings account"""
        account = await self.get_account(account_id)
        if not account or not isinstance(account, SavingsAccount):
            return False
        
        try:
            account.apply_interest()
            
            # Update in database if repository is available
            if self.repository:
                await self.repository.update(account_id, account.to_dict())
            
            return True
        except ValueError:
            return False
    
    async def deactivate_account(self, account_id: str) -> bool:
        """Deactivate an account"""
        account = await self.get_account(account_id)
        if not account:
            return False
        
        account.deactivate()
        
        # Update in database if repository is available
        if self.repository:
            await self.repository.update(account_id, account.to_dict())
        
        return True
    
    async def activate_account(self, account_id: str) -> bool:
        """Activate an account"""
        account = await self.get_account(account_id)
        if not account:
            return False
        
        account.activate()
        
        # Update in database if repository is available
        if self.repository:
            await self.repository.update(account_id, account.to_dict())
        
        return True
    
    async def get_account_balance(self, account_id: str) -> Optional[Decimal]:
        """Get account balance"""
        account = await self.get_account(account_id)
        if not account:
            return None
        return account.balance