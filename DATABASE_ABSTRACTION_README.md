# Database Abstraction Layer Implementation

## Overview

This project implements a database abstraction layer that allows the banking API to work with multiple database backends including SQLite, PostgreSQL, MySQL, and MongoDB. The current implementation provides working implementations for all four database backends.

## Architecture

The database abstraction follows a layered architecture:

1. **Database Interface** - Abstract base class defining the contract for all database implementations
2. **Database Implementations** - Concrete implementations for specific databases (SQLite, PostgreSQL, etc.)
3. **Repository Layer** - Domain-specific data access objects that use the database implementations
4. **Service Layer** - Business logic that uses repositories for data persistence
5. **API Layer** - HTTP endpoints that use services

## Key Components

### Database Interface (`database/base.py`)

Defines the abstract base class `DatabaseInterface` with methods for:
- `connect()` - Establish database connection
- `disconnect()` - Close database connection
- `create()` - Create a new record
- `get()` - Get a record by ID
- `update()` - Update a record by ID
- `delete()` - Delete a record by ID
- `list()` - List records with optional filters

### SQLite Implementation (`database/sqlite.py`)

A fully functional implementation of the database interface using SQLite. Features include:
- Automatic table initialization
- JSON serialization for complex data structures
- Support for all CRUD operations
- Proper error handling and transactions

### PostgreSQL Implementation (`database/postgresql.py`)

A fully functional implementation of the database interface using PostgreSQL. Features include:
- Connection management with asyncpg
- JSONB column support for flexible data storage
- Support for all CRUD operations
- Proper error handling
- Index optimization for performance

### MySQL Implementation (`database/mysql.py`)

A fully functional implementation of the database interface using MySQL. Features include:
- Connection pooling with aiomysql
- JSON column support for flexible data storage
- Support for all CRUD operations
- Proper error handling
- Index optimization for performance

### MongoDB Implementation (`database/mongodb.py`)

A fully functional implementation of the database interface using MongoDB. Features include:
- Connection management with Motor (async MongoDB driver)
- Document-based storage
- Support for all CRUD operations
- Proper error handling

### Database Factory (`database/factory.py`)

Factory pattern implementation for creating database instances:
- Supports SQLite, PostgreSQL, MySQL, and MongoDB
- Global database instance management

### Repository Layer (`database/repository.py`)

Domain-specific repositories for each entity:
- `BankRepository` - Bank data access
- `BranchRepository` - Branch data access
- `CustomerRepository` - Customer data access
- `AccountRepository` - Account data access

## Database Schema

### SQLite Implementation
The SQLite implementation uses the following tables:
1. **banks** - Stores bank information
2. **branches** - Stores branch information with foreign key to banks
3. **customers** - Stores customer information
4. **accounts** - Stores account information with foreign keys to customers and branches

### PostgreSQL Implementation
The PostgreSQL implementation uses the following tables:
1. **banks** - Stores bank information with JSONB data column
2. **branches** - Stores branch information with JSONB data column and bank_id index
3. **customers** - Stores customer information with JSONB data column
4. **accounts** - Stores account information with JSONB data column and indexes on customer_id and branch_id

### MySQL Implementation
The MySQL implementation uses the following tables:
1. **banks** - Stores bank information with JSON data column
2. **branches** - Stores branch information with JSON data column and bank_id index
3. **customers** - Stores customer information with JSON data column
4. **accounts** - Stores account information with JSON data column and indexes on customer_id and branch_id

### MongoDB Implementation
The MongoDB implementation uses the following collections:
1. **banks** - Stores bank documents
2. **branches** - Stores branch documents
3. **customers** - Stores customer documents
4. **accounts** - Stores account documents

## Extending to Other Databases

To add support for other databases:

1. Create a new implementation of `DatabaseInterface`
2. Update the `DatabaseFactory` to support the new database type
3. Implement any database-specific optimizations

## Usage

The database abstraction is automatically initialized when the application starts. Services use repositories to access data, which in turn use the database implementation.

To switch to PostgreSQL, configure the factory:
```python
DatabaseFactory.create_database("postgresql", 
    host="localhost",
    port=5432,
    database="banking",
    username="banking_user",
    password="secure_password"
)
```

To switch to MySQL, configure the factory:
```python
DatabaseFactory.create_database("mysql", 
    host="localhost",
    port=3306,
    database="banking",
    username="banking_user",
    password="secure_password"
)
```

To switch to MongoDB, configure the factory:
```python
DatabaseFactory.create_database("mongodb", 
    connection_string="mongodb://localhost:27017",
    database_name="banking"
)
```

## Benefits

1. **Database Agnostic** - Switch between databases with minimal code changes
2. **Testability** - Easy to mock database implementations for testing
3. **Maintainability** - Clear separation of concerns
4. **Scalability** - Support for enterprise databases
5. **Flexibility** - Different databases for different entities if needed

## Current Limitations

1. Filtering in list operations is basic
2. No support for transactions across multiple operations
3. No connection pooling for high-concurrency scenarios (except MySQL which has built-in pooling)

## Future Enhancements

1. Add connection pooling for SQLite and PostgreSQL
2. Implement advanced querying capabilities
3. Add support for database migrations
4. Implement caching layer for improved performance