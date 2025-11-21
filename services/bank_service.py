"""Bank service for managing banks and branches"""
from typing import Dict, List, Optional
from models.bank import Bank, Branch
from models.base import Address
from database.repository import BankRepository, BranchRepository
from database.factory import get_database


class BankService:
    """Service for managing banks"""
    
    def __init__(self):
        self.banks: Dict[str, Bank] = {}
        self.repository: Optional[BankRepository] = None
    
    async def initialize(self):
        """Initialize the service with database connection"""
        database = await get_database()
        self.repository = BankRepository(database)
    
    async def create_bank(self, name: str, address: Address, bic_code: str) -> Bank:
        """Create a new bank"""
        bank = Bank(name, address, bic_code)
        
        # Save to database if repository is available
        if self.repository:
            await self.repository.create(bank)
        
        self.banks[bank.id] = bank
        return bank
    
    async def get_bank(self, bank_id: str) -> Optional[Bank]:
        """Get a bank by ID"""
        # Check in-memory cache first
        if bank_id in self.banks:
            return self.banks[bank_id]
        
        # If not in cache and repository is available, fetch from database
        if self.repository:
            bank_data = await self.repository.get(bank_id)
            if bank_data:
                # Reconstruct Bank object from data
                address_data = bank_data['address']
                address = Address(
                    street=address_data['street'],
                    city=address_data['city'],
                    state=address_data['state'],
                    zip_code=address_data['zip_code'],
                    country=address_data['country']
                )
                bank = Bank(bank_data['name'], address, bank_data['bic_code'])
                bank.id = bank_data['id']
                # Add to cache
                self.banks[bank_id] = bank
                return bank
        
        return None
    
    async def list_banks(self) -> List[Bank]:
        """List all banks"""
        # If repository is available, fetch from database
        if self.repository:
            banks_data = await self.repository.list()
            banks = []
            for bank_data in banks_data:
                bank_id = bank_data['id']
                # Check cache first
                if bank_id in self.banks:
                    banks.append(self.banks[bank_id])
                else:
                    # Reconstruct Bank object from data
                    address_data = bank_data['address']
                    address = Address(
                        street=address_data['street'],
                        city=address_data['city'],
                        state=address_data['state'],
                        zip_code=address_data['zip_code'],
                        country=address_data['country']
                    )
                    bank = Bank(bank_data['name'], address, bank_data['bic_code'])
                    bank.id = bank_data['id']
                    # Add to cache
                    self.banks[bank_id] = bank
                    banks.append(bank)
            return banks
        
        # Fallback to in-memory storage
        return list(self.banks.values())
    
    async def update_bank(self, bank_id: str, name: Optional[str] = None, 
                   address: Optional[Address] = None, bic_code: Optional[str] = None) -> Optional[Bank]:
        """Update bank information"""
        bank = await self.get_bank(bank_id)
        if not bank:
            return None
        
        if name:
            bank.name = name
        if address:
            bank.address = address
        if bic_code:
            bank.bic_code = bic_code
        
        bank.update_timestamp()
        
        # Update in database if repository is available
        if self.repository:
            await self.repository.update(bank_id, bank.to_dict())
        
        return bank
    
    async def delete_bank(self, bank_id: str) -> bool:
        """Delete a bank"""
        # Delete from database if repository is available
        if self.repository:
            success = await self.repository.delete(bank_id)
            if success:
                # Remove from cache
                if bank_id in self.banks:
                    del self.banks[bank_id]
                return True
            return False
        
        # Fallback to in-memory storage
        if bank_id in self.banks:
            del self.banks[bank_id]
            return True
        return False


class BranchService:
    """Service for managing branches"""
    
    def __init__(self, bank_service: BankService):
        self.bank_service = bank_service
        self.repository: Optional[BranchRepository] = None
    
    async def initialize(self):
        """Initialize the service with database connection"""
        database = await get_database()
        self.repository = BranchRepository(database)
    
    async def create_branch(self, name: str, address: Address, bank_id: str) -> Optional[Branch]:
        """Create a new branch for a bank"""
        bank = await self.bank_service.get_bank(bank_id)
        if not bank:
            return None
        
        branch = Branch(name, address, bank_id)
        bank.add_branch(branch)
        
        # Save to database if repository is available
        if self.repository:
            branch_data = branch.to_dict()
            branch_data['bank_id'] = bank_id
            await self.repository.create(branch_data)
        
        return branch
    
    async def get_branch(self, bank_id: str, branch_id: str) -> Optional[Branch]:
        """Get a branch by ID"""
        bank = await self.bank_service.get_bank(bank_id)
        if not bank:
            return None
        return bank.get_branch(branch_id)
    
    async def list_branches(self, bank_id: str) -> List[Branch]:
        """List all branches for a bank"""
        # If repository is available, fetch from database
        if self.repository:
            branches_data = await self.repository.list_by_bank(bank_id)
            branches = []
            for branch_data in branches_data:
                branch_id = branch_data['id']
                address_data = branch_data['address']
                address = Address(
                    street=address_data['street'],
                    city=address_data['city'],
                    state=address_data['state'],
                    zip_code=address_data['zip_code'],
                    country=address_data['country']
                )
                branch = Branch(branch_data['name'], address, branch_data['bank_id'])
                branch.id = branch_data['id']
                branches.append(branch)
            return branches
        
        # Fallback to bank's branches
        bank = await self.bank_service.get_bank(bank_id)
        if not bank:
            return []
        return bank.list_branches()
    
    async def update_branch(self, bank_id: str, branch_id: str, name: Optional[str] = None,
                     address: Optional[Address] = None) -> Optional[Branch]:
        """Update branch information"""
        branch = await self.get_branch(bank_id, branch_id)
        if not branch:
            return None
        
        if name:
            branch.name = name
        if address:
            branch.address = address
        
        branch.update_timestamp()
        
        # Update in database if repository is available
        if self.repository:
            branch_data = branch.to_dict()
            branch_data['bank_id'] = bank_id
            await self.repository.update(branch_id, branch_data)
        
        return branch
    
    async def delete_branch(self, bank_id: str, branch_id: str) -> bool:
        """Delete a branch"""
        bank = await self.bank_service.get_bank(bank_id)
        if not bank:
            return False
        
        # Delete from database if repository is available
        if self.repository:
            success = await self.repository.delete(branch_id)
            if success:
                # Remove from bank
                if branch_id in bank.branches:
                    del bank.branches[branch_id]
                return True
            return False
        
        # Fallback to in-memory storage
        if branch_id in bank.branches:
            del bank.branches[branch_id]
            return True
        return False