"""MongoDB database implementation"""
from typing import Any, Dict, List, Optional
from database.base import DatabaseInterface, DatabaseException
import json
from datetime import datetime


class MongoDBDatabase(DatabaseInterface):
    """MongoDB database implementation"""
    
    def __init__(self, connection_string: str = "mongodb://localhost:27017", database_name: str = "banking"):
        self.connection_string = connection_string
        self.database_name = database_name
        self.client = None
        self.db = None
    
    async def connect(self) -> None:
        """Establish database connection"""
        try:
            # Import motor (async MongoDB driver) only when needed
            from motor.motor_asyncio import AsyncIOMotorClient
            
            self.client = AsyncIOMotorClient(self.connection_string)
            self.db = self.client[self.database_name]
            
            # Test connection
            await self.client.admin.command('ping')
        except Exception as e:
            raise DatabaseException(f"Failed to connect to MongoDB: {str(e)}")
    
    async def disconnect(self) -> None:
        """Close database connection"""
        if self.client:
            self.client.close()
            self.client = None
            self.db = None
    
    async def create(self, table: str, data: Dict[str, Any]) -> str:
        """Create a new record and return its ID"""
        if not self.db:
            raise DatabaseException("Database not connected")
        
        try:
            # In MongoDB, we use collections instead of tables
            collection = self.db[table]
            
            # MongoDB will automatically generate an _id if not provided
            # But we'll use the record's id for consistency with our model
            record_id = data.get('id')
            if not record_id:
                raise DatabaseException("Record ID is required")
            
            # Add timestamps if not present
            if 'created_at' not in data:
                data['created_at'] = datetime.now().isoformat()
            if 'updated_at' not in data:
                data['updated_at'] = datetime.now().isoformat()
            
            # Insert the document
            result = await collection.insert_one(data)
            
            # Return the record ID
            return str(result.inserted_id) if not record_id else record_id
        except Exception as e:
            raise DatabaseException(f"Failed to create record in MongoDB: {str(e)}")
    
    async def get(self, table: str, record_id: str) -> Optional[Dict[str, Any]]:
        """Get a record by ID"""
        if not self.db:
            raise DatabaseException("Database not connected")
        
        try:
            collection = self.db[table]
            # In MongoDB, we search by _id field
            record = await collection.find_one({"id": record_id})
            
            if record:
                # Convert ObjectId to string for JSON serialization
                if '_id' in record:
                    record['_id'] = str(record['_id'])
                return record
            return None
        except Exception as e:
            raise DatabaseException(f"Failed to get record from MongoDB: {str(e)}")
    
    async def update(self, table: str, record_id: str, data: Dict[str, Any]) -> bool:
        """Update a record by ID"""
        if not self.db:
            raise DatabaseException("Database not connected")
        
        try:
            collection = self.db[table]
            
            # Update timestamp
            data['updated_at'] = datetime.now().isoformat()
            
            # Update the document
            result = await collection.update_one(
                {"id": record_id},
                {"$set": data}
            )
            
            return result.modified_count > 0
        except Exception as e:
            raise DatabaseException(f"Failed to update record in MongoDB: {str(e)}")
    
    async def delete(self, table: str, record_id: str) -> bool:
        """Delete a record by ID"""
        if not self.db:
            raise DatabaseException("Database not connected")
        
        try:
            collection = self.db[table]
            result = await collection.delete_one({"id": record_id})
            return result.deleted_count > 0
        except Exception as e:
            raise DatabaseException(f"Failed to delete record from MongoDB: {str(e)}")
    
    async def list(self, table: str, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """List records with optional filters"""
        if not self.db:
            raise DatabaseException("Database not connected")
        
        try:
            collection = self.db[table]
            
            # Apply filters if provided
            query = filters if filters else {}
            
            # Retrieve all matching documents
            cursor = collection.find(query)
            records = []
            
            async for record in cursor:
                # Convert ObjectId to string for JSON serialization
                if '_id' in record:
                    record['_id'] = str(record['_id'])
                records.append(record)
            
            return records
        except Exception as e:
            raise DatabaseException(f"Failed to list records from MongoDB: {str(e)}")