"""Bank and Branch models"""
from typing import List, Dict, Optional
from models.base import BaseBankingModel, Address
from datetime import datetime


class Branch(BaseBankingModel):
    """Branch model representing a bank branch"""
    
    def __init__(self, name: str, address: Address, bank_id: str):
        super().__init__(name)
        self.address = address
        self.bank_id = bank_id
        self.accounts: List[str] = []  # Account IDs
        self.employees: List[str] = []  # Employee IDs
    
    def add_account(self, account_id: str):
        """Add an account to this branch"""
        if account_id not in self.accounts:
            self.accounts.append(account_id)
            self.update_timestamp()
    
    def add_employee(self, employee_id: str):
        """Add an employee to this branch"""
        if employee_id not in self.employees:
            self.employees.append(employee_id)
            self.update_timestamp()
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "name": self.name,
            "address": self.address.to_dict(),
            "bank_id": self.bank_id,
            "accounts": self.accounts,
            "employees": self.employees,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }


class Bank(BaseBankingModel):
    """Bank model representing a financial institution"""
    
    def __init__(self, name: str, address: Address, bic_code: str):
        super().__init__(name)
        self.address = address
        self.bic_code = bic_code  # Bank Identifier Code
        self.branches: Dict[str, Branch] = {}
        self.customers: List[str] = []  # Customer IDs
    
    def add_branch(self, branch: Branch):
        """Add a branch to this bank"""
        self.branches[branch.id] = branch
        self.update_timestamp()
    
    def add_customer(self, customer_id: str):
        """Add a customer to this bank"""
        if customer_id not in self.customers:
            self.customers.append(customer_id)
            self.update_timestamp()
    
    def get_branch(self, branch_id: str) -> Optional[Branch]:
        """Get a branch by ID"""
        return self.branches.get(branch_id)
    
    def list_branches(self) -> List[Branch]:
        """List all branches"""
        return list(self.branches.values())
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "name": self.name,
            "address": self.address.to_dict(),
            "bic_code": self.bic_code,
            "branches": [branch.id for branch in self.branches.values()],
            "customers": self.customers,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }