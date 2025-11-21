"""Account API endpoints"""
from starlette.responses import JSONResponse
from starlette.endpoints import HTTPEndpoint
from starlette.routing import Route
from services.account_service import AccountService
from models.account import AccountType
from decimal import Decimal
import json


# Initialize service
account_service = AccountService()


class AccountsEndpoint(HTTPEndpoint):
    async def get(self, request):
        """List all accounts"""
        accounts = await account_service.list_accounts()
        return JSONResponse([account.to_dict() for account in accounts])
    
    async def post(self, request):
        """Create a new account"""
        try:
            data = await request.json()
            
            # Validate required fields
            required_fields = ['account_type', 'name', 'customer_id', 'branch_id']
            for field in required_fields:
                if field not in data:
                    return JSONResponse(
                        {"error": f"Missing required field: {field}"}, 
                        status_code=400
                    )
            
            # Convert account type
            try:
                account_type = AccountType(data['account_type'].upper())
            except ValueError:
                return JSONResponse(
                    {"error": f"Invalid account type: {data['account_type']}"}, 
                    status_code=400
                )
            
            # Create account with type-specific parameters
            kwargs = {}
            if account_type == AccountType.SAVINGS:
                if 'interest_rate' in data:
                    kwargs['interest_rate'] = Decimal(str(data['interest_rate']))
            elif account_type == AccountType.CHECKING:
                if 'overdraft_limit' in data:
                    kwargs['overdraft_limit'] = Decimal(str(data['overdraft_limit']))
            elif account_type == AccountType.BUSINESS:
                if 'tax_id' not in data:
                    return JSONResponse(
                        {"error": "Tax ID is required for business accounts"}, 
                        status_code=400
                    )
                kwargs['tax_id'] = data['tax_id']
            
            # Create account
            account = await account_service.create_account(
                account_type=account_type,
                name=data['name'],
                customer_id=data['customer_id'],
                branch_id=data['branch_id'],
                **kwargs
            )
            
            return JSONResponse(account.to_dict(), status_code=201)
        except Exception as e:
            return JSONResponse(
                {"error": f"Failed to create account: {str(e)}"}, 
                status_code=400
            )


class AccountEndpoint(HTTPEndpoint):
    async def get(self, request):
        """Get a specific account"""
        account_id = request.path_params['account_id']
        account = await account_service.get_account(account_id)
        
        if not account:
            return JSONResponse(
                {"error": "Account not found"}, 
                status_code=404
            )
        
        return JSONResponse(account.to_dict())


class AccountBalanceEndpoint(HTTPEndpoint):
    async def get(self, request):
        """Get account balance"""
        account_id = request.path_params['account_id']
        balance = await account_service.get_account_balance(account_id)
        
        if balance is None:
            return JSONResponse(
                {"error": "Account not found"}, 
                status_code=404
            )
        
        return JSONResponse({"balance": str(balance)})


class AccountDepositEndpoint(HTTPEndpoint):
    async def post(self, request):
        """Deposit money into account"""
        account_id = request.path_params['account_id']
        account = await account_service.get_account(account_id)
        
        if not account:
            return JSONResponse(
                {"error": "Account not found"}, 
                status_code=404
            )
        
        try:
            data = await request.json()
            
            if 'amount' not in data:
                return JSONResponse(
                    {"error": "Missing required field: amount"}, 
                    status_code=400
                )
            
            amount = Decimal(str(data['amount']))
            description = data.get('description', 'Deposit')
            
            success = await account_service.deposit(account_id, amount, description)
            
            if not success:
                return JSONResponse(
                    {"error": "Failed to deposit funds"}, 
                    status_code=400
                )
            
            # Return updated account info
            updated_account = await account_service.get_account(account_id)
            if updated_account:
                return JSONResponse(updated_account.to_dict())
            else:
                return JSONResponse(
                    {"error": "Account not found"}, 
                    status_code=404
                )
        except Exception as e:
            return JSONResponse(
                {"error": f"Failed to deposit funds: {str(e)}"}, 
                status_code=400
            )


class AccountWithdrawEndpoint(HTTPEndpoint):
    async def post(self, request):
        """Withdraw money from account"""
        account_id = request.path_params['account_id']
        account = await account_service.get_account(account_id)
        
        if not account:
            return JSONResponse(
                {"error": "Account not found"}, 
                status_code=404
            )
        
        try:
            data = await request.json()
            
            if 'amount' not in data:
                return JSONResponse(
                    {"error": "Missing required field: amount"}, 
                    status_code=400
                )
            
            amount = Decimal(str(data['amount']))
            description = data.get('description', 'Withdrawal')
            
            success = await account_service.withdraw(account_id, amount, description)
            
            if not success:
                return JSONResponse(
                    {"error": "Failed to withdraw funds"}, 
                    status_code=400
                )
            
            # Return updated account info
            updated_account = await account_service.get_account(account_id)
            if updated_account:
                return JSONResponse(updated_account.to_dict())
            else:
                return JSONResponse(
                    {"error": "Account not found"}, 
                    status_code=404
                )
        except Exception as e:
            return JSONResponse(
                {"error": f"Failed to withdraw funds: {str(e)}"}, 
                status_code=400
            )


class AccountTransferEndpoint(HTTPEndpoint):
    async def post(self, request):
        """Transfer money between accounts"""
        from_account_id = request.path_params['account_id']
        from_account = await account_service.get_account(from_account_id)
        
        if not from_account:
            return JSONResponse(
                {"error": "From account not found"}, 
                status_code=404
            )
        
        try:
            data = await request.json()
            
            required_fields = ['to_account_id', 'amount']
            for field in required_fields:
                if field not in data:
                    return JSONResponse(
                        {"error": f"Missing required field: {field}"}, 
                        status_code=400
                    )
            
            to_account_id = data['to_account_id']
            amount = Decimal(str(data['amount']))
            description = data.get('description', 'Transfer')
            
            success = await account_service.transfer(from_account_id, to_account_id, amount, description)
            
            if not success:
                return JSONResponse(
                    {"error": "Failed to transfer funds"}, 
                    status_code=400
                )
            
            # Return updated from account info
            updated_account = await account_service.get_account(from_account_id)
            if updated_account:
                return JSONResponse(updated_account.to_dict())
            else:
                return JSONResponse(
                    {"error": "Account not found"}, 
                    status_code=404
                )
        except Exception as e:
            return JSONResponse(
                {"error": f"Failed to transfer funds: {str(e)}"}, 
                status_code=400
            )


class AccountActivateEndpoint(HTTPEndpoint):
    async def post(self, request):
        """Activate an account"""
        account_id = request.path_params['account_id']
        success = await account_service.activate_account(account_id)
        
        if not success:
            return JSONResponse(
                {"error": "Account not found"}, 
                status_code=404
            )
        
        return JSONResponse({"message": "Account activated successfully"})


class AccountDeactivateEndpoint(HTTPEndpoint):
    async def post(self, request):
        """Deactivate an account"""
        account_id = request.path_params['account_id']
        success = await account_service.deactivate_account(account_id)
        
        if not success:
            return JSONResponse(
                {"error": "Account not found"}, 
                status_code=404
            )
        
        return JSONResponse({"message": "Account deactivated successfully"})


# Define routes
account_routes = [
    Route("/", AccountsEndpoint),
    Route("/{account_id:str}", AccountEndpoint),
    Route("/{account_id:str}/balance", AccountBalanceEndpoint),
    Route("/{account_id:str}/deposit", AccountDepositEndpoint),
    Route("/{account_id:str}/withdraw", AccountWithdrawEndpoint),
    Route("/{account_id:str}/transfer", AccountTransferEndpoint),
    Route("/{account_id:str}/activate", AccountActivateEndpoint),
    Route("/{account_id:str}/deactivate", AccountDeactivateEndpoint),
]