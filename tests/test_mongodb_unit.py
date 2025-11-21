"""Unit test for MongoDB database abstraction"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from database.factory import DatabaseFactory
from database.mongodb import MongoDBDatabase


def test_mongodb_factory_creation():
    """Test MongoDB factory creation"""
    print("Testing MongoDB factory creation...")
    
    # Test factory creation
    db = DatabaseFactory.create_database("mongodb", 
                                       connection_string="mongodb://localhost:27017",
                                       database_name="test_banking")
    
    assert isinstance(db, MongoDBDatabase)
    assert db.connection_string == "mongodb://localhost:27017"
    assert db.database_name == "test_banking"
    print("✓ MongoDB factory creation successful")


def test_mongodb_initialization():
    """Test MongoDB initialization"""
    print("Testing MongoDB initialization...")
    
    db = MongoDBDatabase(connection_string="mongodb://localhost:27017", database_name="test")
    
    assert db.connection_string == "mongodb://localhost:27017"
    assert db.database_name == "test"
    assert db.client is None
    assert db.db is None
    print("✓ MongoDB initialization successful")


if __name__ == "__main__":
    test_mongodb_factory_creation()
    test_mongodb_initialization()
    print("\nAll MongoDB unit tests passed!")