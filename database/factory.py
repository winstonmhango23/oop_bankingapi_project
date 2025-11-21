"""Database factory for creating database instances"""
from typing import Optional
from database.base import DatabaseInterface
from database.sqlite import SQLiteDatabase


class DatabaseFactory:
    """Factory for creating database instances"""
    
    @staticmethod
    def create_database(db_type: str = "sqlite", **kwargs) -> DatabaseInterface:
        """Create a database instance based on the specified type"""
        if db_type.lower() == "sqlite":
            db_path = kwargs.get("db_path", "banking.db")
            return SQLiteDatabase(db_path=db_path)
        elif db_type.lower() == "postgresql":
            # Placeholder for PostgreSQL implementation
            raise NotImplementedError("PostgreSQL implementation not yet available")
        elif db_type.lower() == "mysql":
            # Placeholder for MySQL implementation
            raise NotImplementedError("MySQL implementation not yet available")
        elif db_type.lower() == "mongodb":
            # Placeholder for MongoDB implementation
            raise NotImplementedError("MongoDB implementation not yet available")
        else:
            raise ValueError(f"Unsupported database type: {db_type}")


# Global database instance
_database_instance: Optional[DatabaseInterface] = None


async def get_database() -> DatabaseInterface:
    """Get the global database instance"""
    global _database_instance
    if _database_instance is None:
        _database_instance = DatabaseFactory.create_database()
        await _database_instance.connect()
    return _database_instance


async def close_database() -> None:
    """Close the global database connection"""
    global _database_instance
    if _database_instance:
        await _database_instance.disconnect()
        _database_instance = None