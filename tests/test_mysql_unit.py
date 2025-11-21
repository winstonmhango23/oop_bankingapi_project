"""Unit test for MySQL database abstraction"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from database.factory import DatabaseFactory
from database.mysql import MySQLDatabase


def test_mysql_factory_creation():
    """Test MySQL factory creation"""
    print("Testing MySQL factory creation...")
    
    # Test factory creation
    db = DatabaseFactory.create_database("mysql", 
                                       host="localhost",
                                       port=3306,
                                       database="test_banking",
                                       username="test_user",
                                       password="test_password")
    
    assert isinstance(db, MySQLDatabase)
    assert db.host == "localhost"
    assert db.port == 3306
    assert db.database == "test_banking"
    assert db.username == "test_user"
    assert db.password == "test_password"
    print("✓ MySQL factory creation successful")


def test_mysql_initialization():
    """Test MySQL initialization"""
    print("Testing MySQL initialization...")
    
    db = MySQLDatabase(host="localhost", port=3306, database="test", username="test_user", password="test_password")
    
    assert db.host == "localhost"
    assert db.port == 3306
    assert db.database == "test"
    assert db.username == "test_user"
    assert db.password == "test_password"
    assert db.pool is None
    print("✓ MySQL initialization successful")


if __name__ == "__main__":
    test_mysql_factory_creation()
    test_mysql_initialization()
    print("\nAll MySQL unit tests passed!")