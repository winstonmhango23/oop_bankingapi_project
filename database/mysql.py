"""MySQL database implementation"""
from typing import Any, Dict, List, Optional
from database.base import DatabaseInterface, DatabaseException
import json
import asyncio
import aiomysql
from datetime import datetime


class MySQLDatabase(DatabaseInterface):
    """MySQL database implementation"""
    
    def __init__(self, host: str = "localhost", port: int = 3306, 
                 database: str = "banking", username: str = "root", password: str = ""):
        self.host = host
        self.port = port
        self.database = database
        self.username = username
        self.password = password
        self.pool = None
    
    async def connect(self) -> None:
        """Establish database connection"""
        try:
            # Create connection pool
            self.pool = await aiomysql.create_pool(
                host=self.host,
                port=self.port,
                user=self.username,
                password=self.password,
                db=self.database,
                charset='utf8mb4',
                autocommit=True
            )
            
            # Test connection by executing a simple query
            async with self.pool.acquire() as conn:
                async with conn.cursor() as cur:
                    await cur.execute("SELECT 1")
            
            # Initialize tables
            await self._initialize_tables()
        except Exception as e:
            raise DatabaseException(f"Failed to connect to MySQL: {str(e)}")
    
    async def disconnect(self) -> None:
        """Close database connection"""
        if self.pool:
            self.pool.close()
            await self.pool.wait_closed()
            self.pool = None
    
    async def _initialize_tables(self) -> None:
        """Initialize database tables"""
        if not self.pool:
            raise DatabaseException("Database not connected")
        
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                # Create banks table
                await cur.execute("""
                    CREATE TABLE IF NOT EXISTS banks (
                        id VARCHAR(36) PRIMARY KEY,
                        data JSON NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                    )
                """)
                
                # Create branches table
                await cur.execute("""
                    CREATE TABLE IF NOT EXISTS branches (
                        id VARCHAR(36) PRIMARY KEY,
                        bank_id VARCHAR(36) NOT NULL,
                        data JSON NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                        INDEX idx_bank_id (bank_id)
                    )
                """)
                
                # Create customers table
                await cur.execute("""
                    CREATE TABLE IF NOT EXISTS customers (
                        id VARCHAR(36) PRIMARY KEY,
                        data JSON NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                    )
                """)
                
                # Create accounts table
                await cur.execute("""
                    CREATE TABLE IF NOT EXISTS accounts (
                        id VARCHAR(36) PRIMARY KEY,
                        customer_id VARCHAR(36) NOT NULL,
                        branch_id VARCHAR(36) NOT NULL,
                        data JSON NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                        INDEX idx_customer_id (customer_id),
                        INDEX idx_branch_id (branch_id)
                    )
                """)
                
                await conn.commit()
    
    async def create(self, table: str, data: Dict[str, Any]) -> str:
        """Create a new record and return its ID"""
        if not self.pool:
            raise DatabaseException("Database not connected")
        
        try:
            record_id = data.get('id')
            if not record_id:
                raise DatabaseException("Record ID is required")
            
            # Convert data to JSON string
            data_json = json.dumps(data)
            
            async with self.pool.acquire() as conn:
                async with conn.cursor() as cur:
                    # Insert based on table type
                    if table == 'banks':
                        await cur.execute(
                            "INSERT INTO banks (id, data) VALUES (%s, %s)",
                            (record_id, data_json)
                        )
                    elif table == 'branches':
                        bank_id = data.get('bank_id', '')
                        await cur.execute(
                            "INSERT INTO branches (id, bank_id, data) VALUES (%s, %s, %s)",
                            (record_id, bank_id, data_json)
                        )
                    elif table == 'customers':
                        await cur.execute(
                            "INSERT INTO customers (id, data) VALUES (%s, %s)",
                            (record_id, data_json)
                        )
                    elif table == 'accounts':
                        customer_id = data.get('customer_id', '')
                        branch_id = data.get('branch_id', '')
                        await cur.execute(
                            "INSERT INTO accounts (id, customer_id, branch_id, data) VALUES (%s, %s, %s, %s)",
                            (record_id, customer_id, branch_id, data_json)
                        )
                    else:
                        raise DatabaseException(f"Unsupported table: {table}")
                    
                    await conn.commit()
                    return record_id
        except Exception as e:
            raise DatabaseException(f"Failed to create record in MySQL: {str(e)}")
    
    async def get(self, table: str, record_id: str) -> Optional[Dict[str, Any]]:
        """Get a record by ID"""
        if not self.pool:
            raise DatabaseException("Database not connected")
        
        try:
            async with self.pool.acquire() as conn:
                async with conn.cursor() as cur:
                    await cur.execute(
                        f"SELECT data FROM {table} WHERE id = %s",
                        (record_id,)
                    )
                    result = await cur.fetchone()
                    
                    if result:
                        return json.loads(result[0])
                    return None
        except Exception as e:
            raise DatabaseException(f"Failed to get record from MySQL: {str(e)}")
    
    async def update(self, table: str, record_id: str, data: Dict[str, Any]) -> bool:
        """Update a record by ID"""
        if not self.pool:
            raise DatabaseException("Database not connected")
        
        try:
            # Convert data to JSON string
            data_json = json.dumps(data)
            
            async with self.pool.acquire() as conn:
                async with conn.cursor() as cur:
                    # Update based on table type
                    if table == 'banks':
                        await cur.execute(
                            "UPDATE banks SET data = %s WHERE id = %s",
                            (data_json, record_id)
                        )
                    elif table == 'branches':
                        await cur.execute(
                            "UPDATE branches SET data = %s WHERE id = %s",
                            (data_json, record_id)
                        )
                    elif table == 'customers':
                        await cur.execute(
                            "UPDATE customers SET data = %s WHERE id = %s",
                            (data_json, record_id)
                        )
                    elif table == 'accounts':
                        await cur.execute(
                            "UPDATE accounts SET data = %s WHERE id = %s",
                            (data_json, record_id)
                        )
                    else:
                        raise DatabaseException(f"Unsupported table: {table}")
                    
                    await conn.commit()
                    return cur.rowcount > 0
        except Exception as e:
            raise DatabaseException(f"Failed to update record in MySQL: {str(e)}")
    
    async def delete(self, table: str, record_id: str) -> bool:
        """Delete a record by ID"""
        if not self.pool:
            raise DatabaseException("Database not connected")
        
        try:
            async with self.pool.acquire() as conn:
                async with conn.cursor() as cur:
                    await cur.execute(
                        f"DELETE FROM {table} WHERE id = %s",
                        (record_id,)
                    )
                    
                    await conn.commit()
                    return cur.rowcount > 0
        except Exception as e:
            raise DatabaseException(f"Failed to delete record from MySQL: {str(e)}")
    
    async def list(self, table: str, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """List records with optional filters"""
        if not self.pool:
            raise DatabaseException("Database not connected")
        
        try:
            async with self.pool.acquire() as conn:
                async with conn.cursor() as cur:
                    if filters:
                        # For branches, we might want to filter by bank_id
                        if table == 'branches' and 'bank_id' in filters:
                            await cur.execute(
                                "SELECT data FROM branches WHERE bank_id = %s",
                                (filters['bank_id'],)
                            )
                        else:
                            # For other tables, we don't have specific filters implemented yet
                            await cur.execute(f"SELECT data FROM {table}")
                    else:
                        await cur.execute(f"SELECT data FROM {table}")
                    
                    results = await cur.fetchall()
                    return [json.loads(row[0]) for row in results]
        except Exception as e:
            raise DatabaseException(f"Failed to list records from MySQL: {str(e)}")