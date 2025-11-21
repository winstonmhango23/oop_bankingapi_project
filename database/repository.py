"""Repository classes for data access"""
from typing import Dict, List, Optional, Any
from database.base import DatabaseInterface
from models.bank import Bank
from models.customer import Customer
from models.account import Account


class BankRepository:
    """Repository for bank data access"""
    
    def __init__(self, database: DatabaseInterface):
        self.database = database
    
    async def create(self, bank: Bank) -> str:
        """Create a new bank"""
        data = bank.to_dict()
        return await self.database.create("banks", data)
    
    async def get(self, bank_id: str) -> Optional[Dict[str, Any]]:
        """Get a bank by ID"""
        return await self.database.get("banks", bank_id)
    
    async def update(self, bank_id: str, data: Dict[str, Any]) -> bool:
        """Update a bank"""
        return await self.database.update("banks", bank_id, data)
    
    async def delete(self, bank_id: str) -> bool:
        """Delete a bank"""
        return await self.database.delete("banks", bank_id)
    
    async def list(self) -> List[Dict[str, Any]]:
        """List all banks"""
        return await self.database.list("banks")


class BranchRepository:
    """Repository for branch data access"""
    
    def __init__(self, database: DatabaseInterface):
        self.database = database
    
    async def create(self, branch_data: Dict[str, Any]) -> str:
        """Create a new branch"""
        return await self.database.create("branches", branch_data)
    
    async def get(self, branch_id: str) -> Optional[Dict[str, Any]]:
        """Get a branch by ID"""
        return await self.database.get("branches", branch_id)
    
    async def update(self, branch_id: str, data: Dict[str, Any]) -> bool:
        """Update a branch"""
        return await self.database.update("branches", branch_id, data)
    
    async def delete(self, branch_id: str) -> bool:
        """Delete a branch"""
        return await self.database.delete("branches", branch_id)
    
    async def list_by_bank(self, bank_id: str) -> List[Dict[str, Any]]:
        """List all branches for a bank"""
        return await self.database.list("branches", {"bank_id": bank_id})


class CustomerRepository:
    """Repository for customer data access"""
    
    def __init__(self, database: DatabaseInterface):
        self.database = database
    
    async def create(self, customer: Customer) -> str:
        """Create a new customer"""
        data = customer.to_dict()
        return await self.database.create("customers", data)
    
    async def get(self, customer_id: str) -> Optional[Dict[str, Any]]:
        """Get a customer by ID"""
        return await self.database.get("customers", customer_id)
    
    async def update(self, customer_id: str, data: Dict[str, Any]) -> bool:
        """Update a customer"""
        return await self.database.update("customers", customer_id, data)
    
    async def delete(self, customer_id: str) -> bool:
        """Delete a customer"""
        return await self.database.delete("customers", customer_id)
    
    async def list(self) -> List[Dict[str, Any]]:
        """List all customers"""
        return await self.database.list("customers")


class AccountRepository:
    """Repository for account data access"""
    
    def __init__(self, database: DatabaseInterface):
        self.database = database
    
    async def create(self, account: Account) -> str:
        """Create a new account"""
        data = account.to_dict()
        data['customer_id'] = account.customer_id
        data['branch_id'] = account.branch_id
        return await self.database.create("accounts", data)
    
    async def get(self, account_id: str) -> Optional[Dict[str, Any]]:
        """Get an account by ID"""
        return await self.database.get("accounts", account_id)
    
    async def update(self, account_id: str, data: Dict[str, Any]) -> bool:
        """Update an account"""
        return await self.database.update("accounts", account_id, data)
    
    async def delete(self, account_id: str) -> bool:
        """Delete an account"""
        return await self.database.delete("accounts", account_id)
    
    async def list(self) -> List[Dict[str, Any]]:
        """List all accounts"""
        return await self.database.list("accounts")
    
    async def list_by_customer(self, customer_id: str) -> List[Dict[str, Any]]:
        """List all accounts for a customer"""
        # This would need to be implemented in the database layer
        # For now, we'll get all accounts and filter
        all_accounts = await self.list()
        return [account for account in all_accounts if account.get('customer_id') == customer_id]
    
    async def list_by_branch(self, branch_id: str) -> List[Dict[str, Any]]:
        """List all accounts for a branch"""
        # This would need to be implemented in the database layer
        # For now, we'll get all accounts and filter
        all_accounts = await self.list()
        return [account for account in all_accounts if account.get('branch_id') == branch_id]