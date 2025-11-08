"""Customer and Person models"""
from typing import List, Dict, Optional
from datetime import datetime
from models.base import BaseBankingModel, Address


class Person(BaseBankingModel):
    """Person model representing a human being"""
    
    def __init__(self, name: str, email: str, phone: str, address: Address):
        super().__init__(name)
        self.email = email
        self.phone = phone
        self.address = address
        self.date_of_birth: Optional[datetime] = None
    
    def set_date_of_birth(self, dob: datetime):
        """Set the date of birth"""
        self.date_of_birth = dob
        self.update_timestamp()
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "address": self.address.to_dict(),
            "date_of_birth": self.date_of_birth.isoformat() if self.date_of_birth else None,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }


class Customer(Person):
    """Customer model representing a bank customer"""
    
    def __init__(self, name: str, email: str, phone: str, address: Address, customer_id: str):
        super().__init__(name, email, phone, address)
        self.customer_id = customer_id
        self.accounts: List[str] = []  # Account IDs
        self.kyc_verified = False  # Know Your Customer verification status
    
    def add_account(self, account_id: str):
        """Add an account to this customer"""
        if account_id not in self.accounts:
            self.accounts.append(account_id)
            self.update_timestamp()
    
    def verify_kyc(self):
        """Verify KYC for this customer"""
        self.kyc_verified = True
        self.update_timestamp()
    
    def to_dict(self) -> Dict:
        data = super().to_dict()
        data.update({
            "customer_id": self.customer_id,
            "accounts": self.accounts,
            "kyc_verified": self.kyc_verified
        })
        return data