"""Base database abstraction layer"""
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, TypeVar, Generic
import json

T = TypeVar('T')

class DatabaseInterface(ABC):
    """Abstract base class for database implementations"""
    
    @abstractmethod
    async def connect(self) -> None:
        """Establish database connection"""
        pass
    
    @abstractmethod
    async def disconnect(self) -> None:
        """Close database connection"""
        pass
    
    @abstractmethod
    async def create(self, table: str, data: Dict[str, Any]) -> str:
        """Create a new record and return its ID"""
        pass
    
    @abstractmethod
    async def get(self, table: str, record_id: str) -> Optional[Dict[str, Any]]:
        """Get a record by ID"""
        pass
    
    @abstractmethod
    async def update(self, table: str, record_id: str, data: Dict[str, Any]) -> bool:
        """Update a record by ID"""
        pass
    
    @abstractmethod
    async def delete(self, table: str, record_id: str) -> bool:
        """Delete a record by ID"""
        pass
    
    @abstractmethod
    async def list(self, table: str, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """List records with optional filters"""
        pass


class DatabaseException(Exception):
    """Base exception for database operations"""
    pass


class RecordNotFoundException(DatabaseException):
    """Exception raised when a record is not found"""
    pass


class ConnectionException(DatabaseException):
    """Exception raised when there's a connection issue"""
    pass