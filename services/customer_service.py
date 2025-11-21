"""Customer service for managing customers"""
from typing import Dict, List, Optional
from models.customer import Customer, Person
from models.base import Address
from database.repository import CustomerRepository
from database.factory import get_database


class CustomerService:
    """Service for managing customers"""
    
    def __init__(self):
        self.customers: Dict[str, Customer] = {}
        self.repository: Optional[CustomerRepository] = None
    
    async def initialize(self):
        """Initialize the service with database connection"""
        database = await get_database()
        self.repository = CustomerRepository(database)
    
    async def create_customer(self, name: str, email: str, phone: str, address: Address, customer_id: str) -> Customer:
        """Create a new customer"""
        customer = Customer(name, email, phone, address, customer_id)
        
        # Save to database if repository is available
        if self.repository:
            await self.repository.create(customer)
        
        self.customers[customer.id] = customer
        return customer
    
    async def get_customer(self, customer_id: str) -> Optional[Customer]:
        """Get a customer by ID"""
        # Check in-memory cache first
        if customer_id in self.customers:
            return self.customers[customer_id]
        
        # If not in cache and repository is available, fetch from database
        if self.repository:
            customer_data = await self.repository.get(customer_id)
            if customer_data:
                # Reconstruct Customer object from data
                address_data = customer_data['address']
                address = Address(
                    street=address_data['street'],
                    city=address_data['city'],
                    state=address_data['state'],
                    zip_code=address_data['zip_code'],
                    country=address_data['country']
                )
                customer = Customer(
                    customer_data['name'],
                    customer_data['email'],
                    customer_data['phone'],
                    address,
                    customer_data['customer_id']
                )
                customer.id = customer_data['id']
                # Add to cache
                self.customers[customer_id] = customer
                return customer
        
        return None
    
    async def list_customers(self) -> List[Customer]:
        """List all customers"""
        # If repository is available, fetch from database
        if self.repository:
            customers_data = await self.repository.list()
            customers = []
            for customer_data in customers_data:
                customer_id = customer_data['id']
                # Check cache first
                if customer_id in self.customers:
                    customers.append(self.customers[customer_id])
                else:
                    # Reconstruct Customer object from data
                    address_data = customer_data['address']
                    address = Address(
                        street=address_data['street'],
                        city=address_data['city'],
                        state=address_data['state'],
                        zip_code=address_data['zip_code'],
                        country=address_data['country']
                    )
                    customer = Customer(
                        customer_data['name'],
                        customer_data['email'],
                        customer_data['phone'],
                        address,
                        customer_data['customer_id']
                    )
                    customer.id = customer_data['id']
                    # Add to cache
                    self.customers[customer_id] = customer
                    customers.append(customer)
            return customers
        
        # Fallback to in-memory storage
        return list(self.customers.values())
    
    async def update_customer(self, customer_id: str, name: Optional[str] = None, email: Optional[str] = None,
                       phone: Optional[str] = None, address: Optional[Address] = None) -> Optional[Customer]:
        """Update customer information"""
        customer = await self.get_customer(customer_id)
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
        
        # Update in database if repository is available
        if self.repository:
            await self.repository.update(customer_id, customer.to_dict())
        
        return customer
    
    async def delete_customer(self, customer_id: str) -> bool:
        """Delete a customer"""
        # Delete from database if repository is available
        if self.repository:
            success = await self.repository.delete(customer_id)
            if success:
                # Remove from cache
                if customer_id in self.customers:
                    del self.customers[customer_id]
                return True
            return False
        
        # Fallback to in-memory storage
        if customer_id in self.customers:
            del self.customers[customer_id]
            return True
        return False
    
    async def verify_customer_kyc(self, customer_id: str) -> bool:
        """Verify KYC for a customer"""
        customer = await self.get_customer(customer_id)
        if not customer:
            return False
        
        customer.verify_kyc()
        
        # Update in database if repository is available
        if self.repository:
            await self.repository.update(customer_id, customer.to_dict())
        
        return True