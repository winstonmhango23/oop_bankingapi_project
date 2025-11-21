"""SQLite database implementation"""
import sqlite3
import json
import os
import asyncio
import aiosqlite
from typing import Any, Dict, List, Optional
from database.base import DatabaseInterface, DatabaseException


class SQLiteDatabase(DatabaseInterface):
    """SQLite database implementation"""
    
    def __init__(self, db_path: str = "banking.db"):
        self.db_path = db_path
        self.connection: Optional[aiosqlite.Connection] = None
    
    async def connect(self) -> None:
        """Establish database connection"""
        try:
            self.connection = await aiosqlite.connect(self.db_path)
            await self._initialize_tables()
        except Exception as e:
            raise DatabaseException(f"Failed to connect to SQLite database: {str(e)}")
    
    async def disconnect(self) -> None:
        """Close database connection"""
        if self.connection:
            await self.connection.close()
            self.connection = None
    
    async def _initialize_tables(self) -> None:
        """Initialize database tables"""
        if not self.connection:
            raise DatabaseException("Database not connected")
        
        # Create tables if they don't exist
        await self.connection.execute("""
            CREATE TABLE IF NOT EXISTS banks (
                id TEXT PRIMARY KEY,
                data TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        
        await self.connection.execute("""
            CREATE TABLE IF NOT EXISTS branches (
                id TEXT PRIMARY KEY,
                bank_id TEXT NOT NULL,
                data TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        
        await self.connection.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                id TEXT PRIMARY KEY,
                data TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        
        await self.connection.execute("""
            CREATE TABLE IF NOT EXISTS accounts (
                id TEXT PRIMARY KEY,
                customer_id TEXT NOT NULL,
                branch_id TEXT NOT NULL,
                data TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        
        await self.connection.commit()
    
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
            
            # Get timestamps
            created_at = data.get('created_at', '')
            updated_at = data.get('updated_at', '')
            
            # Insert based on table type
            if table == 'banks':
                await self.connection.execute(
                    "INSERT INTO banks (id, data, created_at, updated_at) VALUES (?, ?, ?, ?)",
                    (record_id, data_json, created_at, updated_at)
                )
            elif table == 'branches':
                bank_id = data.get('bank_id', '')
                await self.connection.execute(
                    "INSERT INTO branches (id, bank_id, data, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
                    (record_id, bank_id, data_json, created_at, updated_at)
                )
            elif table == 'customers':
                await self.connection.execute(
                    "INSERT INTO customers (id, data, created_at, updated_at) VALUES (?, ?, ?, ?)",
                    (record_id, data_json, created_at, updated_at)
                )
            elif table == 'accounts':
                customer_id = data.get('customer_id', '')
                branch_id = data.get('branch_id', '')
                await self.connection.execute(
                    "INSERT INTO accounts (id, customer_id, branch_id, data, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
                    (record_id, customer_id, branch_id, data_json, created_at, updated_at)
                )
            else:
                raise DatabaseException(f"Unsupported table: {table}")
            
            await self.connection.commit()
            return record_id
        except Exception as e:
            await self.connection.rollback()
            raise DatabaseException(f"Failed to create record: {str(e)}")
    
    async def get(self, table: str, record_id: str) -> Optional[Dict[str, Any]]:
        """Get a record by ID"""
        if not self.connection:
            raise DatabaseException("Database not connected")
        
        try:
            cursor = await self.connection.execute(
                f"SELECT data FROM {table} WHERE id = ?", 
                (record_id,)
            )
            row = await cursor.fetchone()
            
            if row:
                return json.loads(row[0])
            return None
        except Exception as e:
            raise DatabaseException(f"Failed to get record: {str(e)}")
    
    async def update(self, table: str, record_id: str, data: Dict[str, Any]) -> bool:
        """Update a record by ID"""
        if not self.connection:
            raise DatabaseException("Database not connected")
        
        try:
            # Convert data to JSON string
            data_json = json.dumps(data)
            
            # Get timestamps
            updated_at = data.get('updated_at', '')
            
            # Update based on table type
            if table == 'banks':
                await self.connection.execute(
                    "UPDATE banks SET data = ?, updated_at = ? WHERE id = ?",
                    (data_json, updated_at, record_id)
                )
            elif table == 'branches':
                await self.connection.execute(
                    "UPDATE branches SET data = ?, updated_at = ? WHERE id = ?",
                    (data_json, updated_at, record_id)
                )
            elif table == 'customers':
                await self.connection.execute(
                    "UPDATE customers SET data = ?, updated_at = ? WHERE id = ?",
                    (data_json, updated_at, record_id)
                )
            elif table == 'accounts':
                await self.connection.execute(
                    "UPDATE accounts SET data = ?, updated_at = ? WHERE id = ?",
                    (data_json, updated_at, record_id)
                )
            else:
                raise DatabaseException(f"Unsupported table: {table}")
            
            await self.connection.commit()
            return True
        except Exception as e:
            await self.connection.rollback()
            raise DatabaseException(f"Failed to update record: {str(e)}")
    
    async def delete(self, table: str, record_id: str) -> bool:
        """Delete a record by ID"""
        if not self.connection:
            raise DatabaseException("Database not connected")
        
        try:
            cursor = await self.connection.execute(
                f"DELETE FROM {table} WHERE id = ?", 
                (record_id,)
            )
            
            await self.connection.commit()
            return cursor.rowcount > 0
        except Exception as e:
            await self.connection.rollback()
            raise DatabaseException(f"Failed to delete record: {str(e)}")
    
    async def list(self, table: str, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """List records with optional filters"""
        if not self.connection:
            raise DatabaseException("Database not connected")
        
        try:
            if filters:
                # For branches, we might want to filter by bank_id
                if table == 'branches' and 'bank_id' in filters:
                    cursor = await self.connection.execute(
                        "SELECT data FROM branches WHERE bank_id = ?",
                        (filters['bank_id'],)
                    )
                else:
                    # For other tables, we don't have specific filters implemented yet
                    cursor = await self.connection.execute(f"SELECT data FROM {table}")
            else:
                cursor = await self.connection.execute(f"SELECT data FROM {table}")
            
            rows = await cursor.fetchall()
            return [json.loads(row[0]) for row in rows]
        except Exception as e:
            raise DatabaseException(f"Failed to list records: {str(e)}")