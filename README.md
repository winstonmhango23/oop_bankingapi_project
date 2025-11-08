# Banking API Project

A comprehensive banking API built with pure Python libraries and Starlette for async functionality. This project demonstrates advanced Object-Oriented Programming concepts in a real-world application.

## Features

- **Bank Management**: Create and manage banks and branches
- **Customer Management**: Register and manage customers with KYC verification
- **Account Management**: Create various account types (savings, checking, business) with specialized features
- **Transaction Processing**: Deposit, withdraw, and transfer funds between accounts
- **Interest Calculation**: Apply interest to savings accounts
- **Account Activation/Deactivation**: Control account status
- **RESTful API**: Full HTTP API with JSON responses

## Project Structure

```
banking_api_project/
├── models/          # Data models using OOP principles
├── services/        # Business logic services
├── api/             # REST API endpoints using Starlette
├── utils/           # Utility functions
├── tests/           # Unit tests
├── app.py           # Application entry point
└── requirements.txt # Python dependencies
```

## OOP Concepts Demonstrated

This project showcases all the OOP concepts we've discussed:

1. **Classes and Objects**: Each entity (Bank, Customer, Account) is a class with multiple instances
2. **Inheritance**: Account types inherit from a base Account class
3. **Polymorphism**: Different account types implement methods differently
4. **Encapsulation**: Data and methods are bundled together with controlled access
5. **Abstraction**: Abstract base classes define contracts for subclasses
6. **Composition**: Complex objects are composed of simpler ones
7. **Method Types**: Instance methods, class methods, and static methods
8. **Properties**: Controlled access to attributes through property decorators

## Installation

1. Clone the repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the API

Start the server:
```bash
python app.py
```

The API will be available at `http://127.0.0.1:8000`

## API Endpoints

### Banks
- `GET /banks` - List all banks
- `POST /banks` - Create a new bank
- `GET /banks/{bank_id}` - Get a specific bank
- `PUT /banks/{bank_id}` - Update a bank
- `DELETE /banks/{bank_id}` - Delete a bank

### Branches
- `GET /banks/{bank_id}/branches` - List all branches for a bank
- `POST /banks/{bank_id}/branches` - Create a new branch
- `GET /banks/{bank_id}/branches/{branch_id}` - Get a specific branch
- `PUT /banks/{bank_id}/branches/{branch_id}` - Update a branch
- `DELETE /banks/{bank_id}/branches/{branch_id}` - Delete a branch

### Customers
- `GET /customers` - List all customers
- `POST /customers` - Create a new customer
- `GET /customers/{customer_id}` - Get a specific customer
- `PUT /customers/{customer_id}` - Update a customer
- `DELETE /customers/{customer_id}` - Delete a customer
- `POST /customers/{customer_id}/verify-kyc` - Verify customer KYC

### Accounts
- `GET /accounts` - List all accounts
- `POST /accounts` - Create a new account
- `GET /accounts/{account_id}` - Get a specific account
- `GET /accounts/{account_id}/balance` - Get account balance
- `POST /accounts/{account_id}/deposit` - Deposit funds
- `POST /accounts/{account_id}/withdraw` - Withdraw funds
- `POST /accounts/{account_id}/transfer` - Transfer funds
- `POST /accounts/{account_id}/activate` - Activate account
- `POST /accounts/{account_id}/deactivate` - Deactivate account

## Example Usage

### Create a Bank
```bash
curl -X POST http://127.0.0.1:8000/banks \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Global Bank",
    "bic_code": "GLBLUSNY",
    "address": {
      "street": "123 Financial District",
      "city": "New York",
      "state": "NY",
      "zip_code": "10001",
      "country": "USA"
    }
  }'
```

### Create a Customer
```bash
curl -X POST http://127.0.0.1:8000/customers \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john.doe@example.com",
    "phone": "+1-555-0123",
    "customer_id": "CUST001",
    "address": {
      "street": "456 Residential Ave",
      "city": "New York",
      "state": "NY",
      "zip_code": "10002",
      "country": "USA"
    }
  }'
```

### Create a Savings Account
```bash
curl -X POST http://127.0.0.1:8000/accounts \
  -H "Content-Type: application/json" \
  -d '{
    "account_type": "savings",
    "name": "John'\''s Savings Account",
    "customer_id": "CUST001",
    "branch_id": "BRANCH001",
    "interest_rate": 0.05
  }'
```

## Running Tests

```bash
python -m unittest tests/test_banking_api.py
```

## Key OOP Design Patterns Used

1. **Service Layer Pattern**: Business logic is separated from API endpoints
2. **Repository Pattern**: Data access is abstracted through service classes
3. **Factory Pattern**: Account creation uses factory pattern for different account types
4. **Singleton Pattern**: Services could be implemented as singletons in a production environment
5. **Observer Pattern**: Transaction processing notifies interested parties

## Error Handling

The API provides comprehensive error handling with appropriate HTTP status codes:
- 200: Success
- 201: Created
- 400: Bad Request
- 404: Not Found
- 500: Internal Server Error

All errors return JSON responses with descriptive error messages.