# Starlette-Based Banking API User Guide

## What is this application?

This is a comprehensive banking API built with Python and Starlette, demonstrating advanced Object-Oriented Programming concepts in a real-world application. It provides a complete set of banking functionalities including bank and branch management, customer registration, account creation and management, and transaction processing.

The API is built with modern async capabilities using Starlette, making it highly performant and scalable. It features a database abstraction layer that supports multiple database backends, with SQLite as the default implementation.

## Key Features

- **Bank Management**: Create and manage banks and branches
- **Customer Management**: Register and manage customers with KYC verification
- **Account Management**: Create various account types (savings, checking, business) with specialized features
- **Transaction Processing**: Deposit, withdraw, and transfer funds between accounts
- **Interest Calculation**: Apply interest to savings accounts
- **Account Activation/Deactivation**: Control account status
- **RESTful API**: Full HTTP API with JSON responses
- **Database Abstraction**: Support for multiple database backends (SQLite, PostgreSQL, MySQL, MongoDB)

## Entities

### 1. Bank
Represents a financial institution with:
- Name
- Address
- BIC code (Bank Identifier Code)
- Branches
- Customers

### 2. Branch
Represents a bank branch with:
- Name
- Address
- Associated bank
- Accounts

### 3. Customer
Represents a bank customer with:
- Name
- Email
- Phone
- Address
- Customer ID
- KYC verification status
- Associated accounts

### 4. Account Types
Different account types with specialized features:

#### Savings Account
- Interest rate
- Interest payment functionality

#### Checking Account
- Overdraft limit
- Overdraft protection

#### Business Account
- Tax ID
- Authorized users management

### 5. Transaction
Represents financial transactions with:
- Transaction type (deposit, withdrawal, transfer)
- Amount
- Description
- Timestamp
- Processing status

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

## How to Access and Use the API

### Installation

1. Clone the repository
2. Install dependencies using uv:
   ```bash
   uv pip install -r requirements.txt
   ```

### Running the API

Start the server:
```bash
python run_server.py
```

The API will be available at `http://127.0.0.1:8006`

### Example Usage

#### Create a Bank
```bash
curl -X POST http://127.0.0.1:8006/banks \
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

#### Create a Customer
```bash
curl -X POST http://127.0.0.1:8006/customers \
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

#### Create a Savings Account
```bash
curl -X POST http://127.0.0.1:8006/accounts \
  -H "Content-Type: application/json" \
  -d '{
    "account_type": "savings",
    "name": "John's Savings Account",
    "customer_id": "CUST001",
    "branch_id": "BRANCH001",
    "interest_rate": 0.05
  }'
```

## Database Configuration

### Supported Databases

The API supports multiple database backends through its database abstraction layer:

1. **SQLite** (Default) - Ready to use with no additional configuration
2. **PostgreSQL** - Fully implemented PostgreSQL support
3. **MySQL** - Fully implemented MySQL support
4. **MongoDB** - Fully implemented MongoDB support

### Default Database (SQLite)

The application uses SQLite as the default database, which requires no additional setup. The database file is automatically created as `banking.db` in the project root directory.

### Configuring PostgreSQL

To use PostgreSQL instead of SQLite:

1. Ensure PostgreSQL is installed and running on your system
2. Create a database for the application:
   ```sql
   CREATE DATABASE banking;
   ```
3. Create a user with appropriate permissions:
   ```sql
   CREATE USER banking_user WITH PASSWORD 'secure_password';
   GRANT ALL PRIVILEGES ON DATABASE banking TO banking_user;
   ```
4. Install the required Python dependencies:
   ```bash
   uv pip install asyncpg
   ```

5. Configure the database type in the factory:
   ```python
   # In your application configuration
   DatabaseFactory.create_database("postgresql", 
       host="localhost",
       port=5432,
       database="banking",
       username="banking_user",
       password="secure_password"
   )
   ```

PostgreSQL connection parameters:
- `host`: PostgreSQL server host (default: "localhost")
- `port`: PostgreSQL server port (default: 5432)
- `database`: Name of the database to use (default: "banking")
- `username`: PostgreSQL username (default: "postgres")
- `password`: PostgreSQL password (default: "")

### Configuring MySQL

To use MySQL instead of SQLite:

1. Ensure MySQL is installed and running on your system
2. Create a database for the application:
   ```sql
   CREATE DATABASE banking;
   ```
3. Create a user with appropriate permissions:
   ```sql
   CREATE USER 'banking_user'@'localhost' IDENTIFIED BY 'secure_password';
   GRANT ALL PRIVILEGES ON banking.* TO 'banking_user'@'localhost';
   FLUSH PRIVILEGES;
   ```
4. Install the required Python dependencies:
   ```bash
   uv pip install aiomysql
   ```

5. Configure the database type in the factory:
   ```python
   # In your application configuration
   DatabaseFactory.create_database("mysql", 
       host="localhost",
       port=3306,
       database="banking",
       username="banking_user",
       password="secure_password"
   )
   ```

MySQL connection parameters:
- `host`: MySQL server host (default: "localhost")
- `port`: MySQL server port (default: 3306)
- `database`: Name of the database to use (default: "banking")
- `username`: MySQL username (default: "root")
- `password`: MySQL password (default: "")

### Configuring MongoDB

To use MongoDB instead of SQLite:

1. Ensure MongoDB is installed and running on your system
2. Install the required Python dependencies:
   ```bash
   uv pip install motor
   ```

3. Configure the database type in the factory:
   ```python
   # In your application configuration
   DatabaseFactory.create_database("mongodb", 
       connection_string="mongodb://localhost:27017",
       database_name="banking"
   )
   ```

MongoDB connection parameters:
- `connection_string`: MongoDB connection string (default: "mongodb://localhost:27017")
- `database_name`: Name of the database to use (default: "banking")

## Running Tests

```bash
python -m pytest tests/
```

## Error Handling

The API provides comprehensive error handling with appropriate HTTP status codes:
- 200: Success
- 201: Created
- 400: Bad Request
- 404: Not Found
- 500: Internal Server Error

All errors return JSON responses with descriptive error messages.