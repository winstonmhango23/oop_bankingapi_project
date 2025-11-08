"""Customer service for managing customers"""
from typing import Dict, List, Optional
from models.customer import Customer, Person
from models.base import Address


class CustomerService:
    """Service for managing customers"""
    
    def __init__(self):
        self.customers: Dict[str, Customer] = {}
    
    def create_customer(self, name: str, email: str, phone: str, address: Address, customer_id: str) -> Customer:
        """Create a new customer"""
        customer = Customer(name, email, phone, address, customer_id)
        self.customers[customer.id] = customer
        return customer
    
    def get_customer(self, customer_id: str) -> Optional[Customer]:
        """Get a customer by ID"""
        return self.customers.get(customer_id)
    
    def list_customers(self) -> List[Customer]:
        """List all customers"""
        return list(self.customers.values())
    
    def update_customer(self, customer_id: str, name: Optional[str] = None, email: Optional[str] = None,
                       phone: Optional[str] = None, address: Optional[Address] = None) -> Optional[Customer]:
        """Update customer information"""
        customer = self.get_customer(customer_id)
        if not customer:
            return None
        
        if name:
            customer.name = name
        if email:
            customer.email = email
        if phone:
            customer.phone = phone
        if address:
            customer.address = address
        
        customer.update_timestamp()
        return customer
    
    def delete_customer(self, customer_id: str) -> bool:
        """Delete a customer"""
        if customer_id in self.customers:
            del self.customers[customer_id]
            return True
        return False
    
    def verify_customer_kyc(self, customer_id: str) -> bool:
        """Verify KYC for a customer"""
        customer = self.get_customer(customer_id)
        if not customer:
            return False
        
        customer.verify_kyc()
        return True