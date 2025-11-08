"""Bank service for managing banks and branches"""
from typing import Dict, List, Optional
from models.bank import Bank, Branch
from models.base import Address


class BankService:
    """Service for managing banks"""
    
    def __init__(self):
        self.banks: Dict[str, Bank] = {}
    
    def create_bank(self, name: str, address: Address, bic_code: str) -> Bank:
        """Create a new bank"""
        bank = Bank(name, address, bic_code)
        self.banks[bank.id] = bank
        return bank
    
    def get_bank(self, bank_id: str) -> Optional[Bank]:
        """Get a bank by ID"""
        return self.banks.get(bank_id)
    
    def list_banks(self) -> List[Bank]:
        """List all banks"""
        return list(self.banks.values())
    
    def update_bank(self, bank_id: str, name: Optional[str] = None, 
                   address: Optional[Address] = None, bic_code: Optional[str] = None) -> Optional[Bank]:
        """Update bank information"""
        bank = self.get_bank(bank_id)
        if not bank:
            return None
        
        if name:
            bank.name = name
        if address:
            bank.address = address
        if bic_code:
            bank.bic_code = bic_code
        
        bank.update_timestamp()
        return bank
    
    def delete_bank(self, bank_id: str) -> bool:
        """Delete a bank"""
        if bank_id in self.banks:
            del self.banks[bank_id]
            return True
        return False


class BranchService:
    """Service for managing branches"""
    
    def __init__(self, bank_service: BankService):
        self.bank_service = bank_service
    
    def create_branch(self, name: str, address: Address, bank_id: str) -> Optional[Branch]:
        """Create a new branch for a bank"""
        bank = self.bank_service.get_bank(bank_id)
        if not bank:
            return None
        
        branch = Branch(name, address, bank_id)
        bank.add_branch(branch)
        return branch
    
    def get_branch(self, bank_id: str, branch_id: str) -> Optional[Branch]:
        """Get a branch by ID"""
        bank = self.bank_service.get_bank(bank_id)
        if not bank:
            return None
        return bank.get_branch(branch_id)
    
    def list_branches(self, bank_id: str) -> List[Branch]:
        """List all branches for a bank"""
        bank = self.bank_service.get_bank(bank_id)
        if not bank:
            return []
        return bank.list_branches()
    
    def update_branch(self, bank_id: str, branch_id: str, name: Optional[str] = None,
                     address: Optional[Address] = None) -> Optional[Branch]:
        """Update branch information"""
        branch = self.get_branch(bank_id, branch_id)
        if not branch:
            return None
        
        if name:
            branch.name = name
        if address:
            branch.address = address
        
        branch.update_timestamp()
        return branch
    
    def delete_branch(self, bank_id: str, branch_id: str) -> bool:
        """Delete a branch"""
        bank = self.bank_service.get_bank(bank_id)
        if not bank:
            return False
        
        if branch_id in bank.branches:
            del bank.branches[branch_id]
            return True
        return False