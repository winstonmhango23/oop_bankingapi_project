"""Unit test for PostgreSQL database abstraction"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from database.factory import DatabaseFactory
from database.postgresql import PostgreSQLDatabase


def test_postgresql_factory_creation():
    """Test PostgreSQL factory creation"""
    print("Testing PostgreSQL factory creation...")
    
    # Test factory creation
    db = DatabaseFactory.create_database("postgresql", 
                                       host="localhost",
                                       port=5432,
                                       database="test_banking",
                                       username="test_user",
                                       password="test_password")
    
    assert isinstance(db, PostgreSQLDatabase)
    assert db.host == "localhost"
    assert db.port == 5432
    assert db.database == "test_banking"
    assert db.username == "test_user"
    assert db.password == "test_password"
    print("✓ PostgreSQL factory creation successful")


def test_postgresql_initialization():
    """Test PostgreSQL initialization"""
    print("Testing PostgreSQL initialization...")
    
    db = PostgreSQLDatabase(host="localhost", port=5432, database="test", username="test_user", password="test_password")
    
    assert db.host == "localhost"
    assert db.port == 5432
    assert db.database == "test"
    assert db.username == "test_user"
    assert db.password == "test_password"
    assert db.connection is None
    print("✓ PostgreSQL initialization successful")


if __name__ == "__main__":
    test_postgresql_factory_creation()
    test_postgresql_initialization()
    print("\nAll PostgreSQL unit tests passed!")