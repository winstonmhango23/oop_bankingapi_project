"""PostgreSQL database implementation"""
from typing import Any, Dict, List, Optional
from database.base import DatabaseInterface, DatabaseException
import json
import asyncpg
from datetime import datetime


class PostgreSQLDatabase(DatabaseInterface):
    """PostgreSQL database implementation"""
    
    def __init__(self, host: str = "localhost", port: int = 5432, 
                 database: str = "banking", username: str = "postgres", password: str = ""):
        self.host = host
        self.port = port
        self.database = database
        self.username = username
        self.password = password
        self.connection = None
    
    async def connect(self) -> None:
        """Establish database connection"""
        try:
            # Create connection
            self.connection = await asyncpg.connect(
                host=self.host,
                port=self.port,
                database=self.database,
                user=self.username,
                password=self.password
            )
            
            # Initialize tables
            await self._initialize_tables()
        except Exception as e:
            raise DatabaseException(f"Failed to connect to PostgreSQL: {str(e)}")
    
    async def disconnect(self) -> None:
        """Close database connection"""
        if self.connection:
            await self.connection.close()
            self.connection = None
    
    async def _initialize_tables(self) -> None:
        """Initialize database tables"""
        if not self.connection:
            raise DatabaseException("Database not connected")
        
        # Create banks table
        await self.connection.execute("""
            CREATE TABLE IF NOT EXISTS banks (
                id TEXT PRIMARY KEY,
                data JSONB NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create branches table
        await self.connection.execute("""
            CREATE TABLE IF NOT EXISTS branches (
                id TEXT PRIMARY KEY,
                bank_id TEXT NOT NULL,
                data JSONB NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create customers table
        await self.connection.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                id TEXT PRIMARY KEY,
                data JSONB NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create accounts table
        await self.connection.execute("""
            CREATE TABLE IF NOT EXISTS accounts (
                id TEXT PRIMARY KEY,
                customer_id TEXT NOT NULL,
                branch_id TEXT NOT NULL,
                data JSONB NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create indexes for better performance
        try:
            await self.connection.execute("CREATE INDEX IF NOT EXISTS idx_branches_bank_id ON branches (bank_id)")
            await self.connection.execute("CREATE INDEX IF NOT EXISTS idx_accounts_customer_id ON accounts (customer_id)")
            await self.connection.execute("CREATE INDEX IF NOT EXISTS idx_accounts_branch_id ON accounts (branch_id)")
        except:
            # Indexes might already exist, ignore errors
            pass
    
    async def create(self, table: str, data: Dict[str, Any]) -> str:
        """Create a new record and return its ID"""
        if not self.connection:
            raise DatabaseException("Database not connected")
        
        try:
            record_id = data.get('id')
            if not record_id:
                raise DatabaseException("Record ID is required")
            
            # Convert data to JSON string
            data_json = json.dumps(data)
            
            # Insert based on table type
            if table == 'banks':
                await self.connection.execute(
                    "INSERT INTO banks (id, data) VALUES ($1, $2)",
                    record_id, data_json
                )
            elif table == 'branches':
                bank_id = data.get('bank_id', '')
                await self.connection.execute(
                    "INSERT INTO branches (id, bank_id, data) VALUES ($1, $2, $3)",
                    record_id, bank_id, data_json
                )
            elif table == 'customers':
                await self.connection.execute(
                    "INSERT INTO customers (id, data) VALUES ($1, $2)",
                    record_id, data_json
                )
            elif table == 'accounts':
                customer_id = data.get('customer_id', '')
                branch_id = data.get('branch_id', '')
                await self.connection.execute(
                    "INSERT INTO accounts (id, customer_id, branch_id, data) VALUES ($1, $2, $3, $4)",
                    record_id, customer_id, branch_id, data_json
                )
            else:
                raise DatabaseException(f"Unsupported table: {table}")
            
            return record_id
        except Exception as e:
            raise DatabaseException(f"Failed to create record in PostgreSQL: {str(e)}")
    
    async def get(self, table: str, record_id: str) -> Optional[Dict[str, Any]]:
        """Get a record by ID"""
        if not self.connection:
            raise DatabaseException("Database not connected")
        
        try:
            row = await self.connection.fetchrow(
                f"SELECT data FROM {table} WHERE id = $1",
                record_id
            )
            
            if row:
                return json.loads(row['data'])
            return None
        except Exception as e:
            raise DatabaseException(f"Failed to get record from PostgreSQL: {str(e)}")
    
    async def update(self, table: str, record_id: str, data: Dict[str, Any]) -> bool:
        """Update a record by ID"""
        if not self.connection:
            raise DatabaseException("Database not connected")
        
        try:
            # Convert data to JSON string
            data_json = json.dumps(data)
            
            # Update based on table type
            if table == 'banks':
                result = await self.connection.execute(
                    "UPDATE banks SET data = $1 WHERE id = $2",
                    data_json, record_id
                )
            elif table == 'branches':
                result = await self.connection.execute(
                    "UPDATE branches SET data = $1 WHERE id = $2",
                    data_json, record_id
                )
            elif table == 'customers':
                result = await self.connection.execute(
                    "UPDATE customers SET data = $1 WHERE id = $2",
                    data_json, record_id
                )
            elif table == 'accounts':
                result = await self.connection.execute(
                    "UPDATE accounts SET data = $1 WHERE id = $2",
                    data_json, record_id
                )
            else:
                raise DatabaseException(f"Unsupported table: {table}")
            
            # Parse the result to check if any rows were affected
            # Result format is "UPDATE X" where X is the number of rows
            rows_affected = int(result.split()[1]) if 'UPDATE' in result else 0
            return rows_affected > 0
        except Exception as e:
            raise DatabaseException(f"Failed to update record in PostgreSQL: {str(e)}")
    
    async def delete(self, table: str, record_id: str) -> bool:
        """Delete a record by ID"""
        if not self.connection:
            raise DatabaseException("Database not connected")
        
        try:
            result = await self.connection.execute(
                f"DELETE FROM {table} WHERE id = $1",
                record_id
            )
            
            # Parse the result to check if any rows were affected
            # Result format is "DELETE X" where X is the number of rows
            rows_affected = int(result.split()[1]) if 'DELETE' in result else 0
            return rows_affected > 0
        except Exception as e:
            raise DatabaseException(f"Failed to delete record from PostgreSQL: {str(e)}")
    
    async def list(self, table: str, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """List records with optional filters"""
        if not self.connection:
            raise DatabaseException("Database not connected")
        
        try:
            if filters:
                # For branches, we might want to filter by bank_id
                if table == 'branches' and 'bank_id' in filters:
                    rows = await self.connection.fetch(
                        "SELECT data FROM branches WHERE bank_id = $1",
                        filters['bank_id']
                    )
                else:
                    # For other tables, we don't have specific filters implemented yet
                    rows = await self.connection.fetch(f"SELECT data FROM {table}")
            else:
                rows = await self.connection.fetch(f"SELECT data FROM {table}")
            
            return [json.loads(row['data']) for row in rows]
        except Exception as e:
            raise DatabaseException(f"Failed to list records from PostgreSQL: {str(e)}")