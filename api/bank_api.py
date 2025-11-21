"""Bank API endpoints"""
from starlette.responses import JSONResponse
from starlette.endpoints import HTTPEndpoint
from starlette.routing import Route
from services.bank_service import BankService, BranchService
from models.base import Address
import json


# Initialize services
bank_service = BankService()
branch_service = BranchService(bank_service)


class BanksEndpoint(HTTPEndpoint):
    async def get(self, request):
        """List all banks"""
        banks = await bank_service.list_banks()
        return JSONResponse([bank.to_dict() for bank in banks])
    
    async def post(self, request):
        """Create a new bank"""
        try:
            data = await request.json()
            
            # Validate required fields
            required_fields = ['name', 'address', 'bic_code']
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
            
            # Create bank
            bank = await bank_service.create_bank(
                name=data['name'],
                address=address,
                bic_code=data['bic_code']
            )
            
            return JSONResponse(bank.to_dict(), status_code=201)
        except Exception as e:
            return JSONResponse(
                {"error": f"Failed to create bank: {str(e)}"}, 
                status_code=400
            )


class BankEndpoint(HTTPEndpoint):
    async def get(self, request):
        """Get a specific bank"""
        bank_id = request.path_params['bank_id']
        bank = await bank_service.get_bank(bank_id)
        
        if not bank:
            return JSONResponse(
                {"error": "Bank not found"}, 
                status_code=404
            )
        
        return JSONResponse(bank.to_dict())
    
    async def put(self, request):
        """Update a bank"""
        bank_id = request.path_params['bank_id']
        bank = await bank_service.get_bank(bank_id)
        
        if not bank:
            return JSONResponse(
                {"error": "Bank not found"}, 
                status_code=404
            )
        
        try:
            data = await request.json()
            
            # Update bank
            updated_bank = await bank_service.update_bank(
                bank_id=bank_id,
                name=data.get('name'),
                bic_code=data.get('bic_code')
            )
            
            if updated_bank:
                return JSONResponse(updated_bank.to_dict())
            else:
                return JSONResponse(
                    {"error": "Failed to update bank"}, 
                    status_code=400
                )
        except Exception as e:
            return JSONResponse(
                {"error": f"Failed to update bank: {str(e)}"}, 
                status_code=400
            )
    
    async def delete(self, request):
        """Delete a bank"""
        bank_id = request.path_params['bank_id']
        success = await bank_service.delete_bank(bank_id)
        
        if not success:
            return JSONResponse(
                {"error": "Bank not found"}, 
                status_code=404
            )
        
        return JSONResponse({"message": "Bank deleted successfully"})


class BranchesEndpoint(HTTPEndpoint):
    async def get(self, request):
        """List all branches for a bank"""
        bank_id = request.path_params['bank_id']
        branches = await branch_service.list_branches(bank_id)
        return JSONResponse([branch.to_dict() for branch in branches])
    
    async def post(self, request):
        """Create a new branch"""
        bank_id = request.path_params['bank_id']
        
        # Check if bank exists
        bank = await bank_service.get_bank(bank_id)
        if not bank:
            return JSONResponse(
                {"error": "Bank not found"}, 
                status_code=404
            )
        
        try:
            data = await request.json()
            
            # Validate required fields
            required_fields = ['name', 'address']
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
            
            # Create branch
            branch = await branch_service.create_branch(
                name=data['name'],
                address=address,
                bank_id=bank_id
            )
            
            if not branch:
                return JSONResponse(
                    {"error": "Failed to create branch"}, 
                    status_code=400
                )
            
            return JSONResponse(branch.to_dict(), status_code=201)
        except Exception as e:
            return JSONResponse(
                {"error": f"Failed to create branch: {str(e)}"}, 
                status_code=400
            )


class BranchEndpoint(HTTPEndpoint):
    async def get(self, request):
        """Get a specific branch"""
        bank_id = request.path_params['bank_id']
        branch_id = request.path_params['branch_id']
        branch = await branch_service.get_branch(bank_id, branch_id)
        
        if not branch:
            return JSONResponse(
                {"error": "Branch not found"}, 
                status_code=404
            )
        
        return JSONResponse(branch.to_dict())
    
    async def put(self, request):
        """Update a branch"""
        bank_id = request.path_params['bank_id']
        branch_id = request.path_params['branch_id']
        branch = await branch_service.get_branch(bank_id, branch_id)
        
        if not branch:
            return JSONResponse(
                {"error": "Branch not found"}, 
                status_code=404
            )
        
        try:
            data = await request.json()
            
            # Update branch
            updated_branch = await branch_service.update_branch(
                bank_id=bank_id,
                branch_id=branch_id,
                name=data.get('name')
            )
            
            if updated_branch:
                return JSONResponse(updated_branch.to_dict())
            else:
                return JSONResponse(
                    {"error": "Failed to update branch"}, 
                    status_code=400
                )
        except Exception as e:
            return JSONResponse(
                {"error": f"Failed to update branch: {str(e)}"}, 
                status_code=400
            )
    
    async def delete(self, request):
        """Delete a branch"""
        bank_id = request.path_params['bank_id']
        branch_id = request.path_params['branch_id']
        success = await branch_service.delete_branch(bank_id, branch_id)
        
        if not success:
            return JSONResponse(
                {"error": "Branch not found"}, 
                status_code=404
            )
        
        return JSONResponse({"message": "Branch deleted successfully"})


# Define routes
bank_routes = [
    Route("/", BanksEndpoint),
    Route("/{bank_id:str}", BankEndpoint),
    Route("/{bank_id:str}/branches", BranchesEndpoint),
    Route("/{bank_id:str}/branches/{branch_id:str}", BranchEndpoint),
]