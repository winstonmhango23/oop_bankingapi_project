"""Database factory for creating database instances"""
from typing import Optional
from database.base import DatabaseInterface
from database.sqlite import SQLiteDatabase
from database.mongodb import MongoDBDatabase
from database.mysql import MySQLDatabase
from database.postgresql import PostgreSQLDatabase


class DatabaseFactory:
    """Factory for creating database instances"""
    
    @staticmethod
    def create_database(db_type: str = "sqlite", **kwargs) -> DatabaseInterface:
        """Create a database instance based on the specified type"""
        if db_type.lower() == "sqlite":
            db_path = kwargs.get("db_path", "banking.db")
            return SQLiteDatabase(db_path=db_path)
        elif db_type.lower() == "postgresql":
            host = kwargs.get("host", "localhost")
            port = kwargs.get("port", 5432)
            database = kwargs.get("database", "banking")
            username = kwargs.get("username", "postgres")
            password = kwargs.get("password", "")
            return PostgreSQLDatabase(host=host, port=port, database=database, username=username, password=password)
        elif db_type.lower() == "mysql":
            host = kwargs.get("host", "localhost")
            port = kwargs.get("port", 3306)
            database = kwargs.get("database", "banking")
            username = kwargs.get("username", "root")
            password = kwargs.get("password", "")
            return MySQLDatabase(host=host, port=port, database=database, username=username, password=password)
        elif db_type.lower() == "mongodb":
            connection_string = kwargs.get("connection_string", "mongodb://localhost:27017")
            database_name = kwargs.get("database_name", "banking")
            return MongoDBDatabase(connection_string=connection_string, database_name=database_name)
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