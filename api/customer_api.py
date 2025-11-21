"""Customer API endpoints"""
from starlette.responses import JSONResponse
from starlette.endpoints import HTTPEndpoint
from starlette.routing import Route
from services.customer_service import CustomerService
from models.base import Address
import json


# Initialize service
customer_service = CustomerService()


class CustomersEndpoint(HTTPEndpoint):
    async def get(self, request):
        """List all customers"""
        customers = await customer_service.list_customers()
        return JSONResponse([customer.to_dict() for customer in customers])
    
    async def post(self, request):
        """Create a new customer"""
        try:
            data = await request.json()
            
            # Validate required fields
            required_fields = ['name', 'email', 'phone', 'address', 'customer_id']
            for field in required_fields:
                if field not in data:
                    return JSONResponse(
                        {"error": f"Missing required field: {field}"}, 
                        status_code=400
                    )
            
            # Create address object
            address_data = data['address']
            address = Address(
                street=address_data['street'],
                city=address_data['city'],
                state=address_data['state'],
                zip_code=address_data['zip_code'],
                country=address_data['country']
            )
            
            # Create customer
            customer = await customer_service.create_customer(
                name=data['name'],
                email=data['email'],
                phone=data['phone'],
                address=address,
                customer_id=data['customer_id']
            )
            
            return JSONResponse(customer.to_dict(), status_code=201)
        except Exception as e:
            return JSONResponse(
                {"error": f"Failed to create customer: {str(e)}"}, 
                status_code=400
            )


class CustomerEndpoint(HTTPEndpoint):
    async def get(self, request):
        """Get a specific customer"""
        customer_id = request.path_params['customer_id']
        customer = await customer_service.get_customer(customer_id)
        
        if not customer:
            return JSONResponse(
                {"error": "Customer not found"}, 
                status_code=404
            )
        
        return JSONResponse(customer.to_dict())
    
    async def put(self, request):
        """Update a customer"""
        customer_id = request.path_params['customer_id']
        customer = await customer_service.get_customer(customer_id)
        
        if not customer:
            return JSONResponse(
                {"error": "Customer not found"}, 
                status_code=404
            )
        
        try:
            data = await request.json()
            
            # Update customer
            updated_customer = await customer_service.update_customer(
                customer_id=customer_id,
                name=data.get('name'),
                email=data.get('email'),
                phone=data.get('phone')
            )
            
            if updated_customer:
                return JSONResponse(updated_customer.to_dict())
            else:
                return JSONResponse(
                    {"error": "Failed to update customer"}, 
                    status_code=400
                )
        except Exception as e:
            return JSONResponse(
                {"error": f"Failed to update customer: {str(e)}"}, 
                status_code=400
            )
    
    async def delete(self, request):
        """Delete a customer"""
        customer_id = request.path_params['customer_id']
        success = await customer_service.delete_customer(customer_id)
        
        if not success:
            return JSONResponse(
                {"error": "Customer not found"}, 
                status_code=404
            )
        
        return JSONResponse({"message": "Customer deleted successfully"})


class CustomerKYCVerifyEndpoint(HTTPEndpoint):
    async def post(self, request):
        """Verify customer KYC"""
        customer_id = request.path_params['customer_id']
        success = await customer_service.verify_customer_kyc(customer_id)
        
        if not success:
            return JSONResponse(
                {"error": "Customer not found"}, 
                status_code=404
            )
        
        return JSONResponse({"message": "Customer KYC verified successfully"})


# Define routes
customer_routes = [
    Route("/", CustomersEndpoint),
    Route("/{customer_id:str}", CustomerEndpoint),
    Route("/{customer_id:str}/verify-kyc", CustomerKYCVerifyEndpoint),
]