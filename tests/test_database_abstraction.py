"""Test database abstraction layer"""
import asyncio
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from database.factory import DatabaseFactory
from database.sqlite import SQLiteDatabase
from database.base import DatabaseInterface


async def test_database_abstraction():
    """Test the database abstraction layer"""
    print("Testing database abstraction layer...")
    
    # Test factory creation
    try:
        db = DatabaseFactory.create_database("sqlite", db_path="test.db")
        print("✓ Database factory creation successful")
        assert isinstance(db, DatabaseInterface)
        assert isinstance(db, SQLiteDatabase)
    except Exception as e:
        print(f"✗ Database factory creation failed: {e}")
        return False
    
    # Test connection
    try:
        await db.connect()
        print("✓ Database connection successful")
    except Exception as e:
        print(f"✗ Database connection failed: {e}")
        return False
    
    # Test create operation
    try:
        test_data = {
            "id": "test123",
            "name": "Test Bank",
            "created_at": "2023-01-01T00:00:00",
            "updated_at": "2023-01-01T00:00:00"
        }
        record_id = await db.create("banks", test_data)
        print("✓ Create operation successful")
        assert record_id == "test123"
    except Exception as e:
        print(f"✗ Create operation failed: {e}")
        await db.disconnect()
        return False
    
    # Test get operation
    try:
        retrieved_data = await db.get("banks", "test123")
        print("✓ Get operation successful")
        assert retrieved_data is not None
        assert retrieved_data["name"] == "Test Bank"
    except Exception as e:
        print(f"✗ Get operation failed: {e}")
        await db.disconnect()
        return False
    
    # Test update operation
    try:
        updated_data = {
            "id": "test123",
            "name": "Updated Test Bank",
            "created_at": "2023-01-01T00:00:00",
            "updated_at": "2023-01-02T00:00:00"
        }
        success = await db.update("banks", "test123", updated_data)
        print("✓ Update operation successful")
        assert success is True
    except Exception as e:
        print(f"✗ Update operation failed: {e}")
        await db.disconnect()
        return False
    
    # Test list operation
    try:
        all_banks = await db.list("banks")
        print("✓ List operation successful")
        assert len(all_banks) == 1
        assert all_banks[0]["name"] == "Updated Test Bank"
    except Exception as e:
        print(f"✗ List operation failed: {e}")
        await db.disconnect()
        return False
    
    # Test delete operation
    try:
        success = await db.delete("banks", "test123")
        print("✓ Delete operation successful")
        assert success is True
    except Exception as e:
        print(f"✗ Delete operation failed: {e}")
        await db.disconnect()
        return False
    
    # Test disconnection
    try:
        await db.disconnect()
        print("✓ Database disconnection successful")
    except Exception as e:
        print(f"✗ Database disconnection failed: {e}")
        return False
    
    # Clean up test database file
    try:
        if os.path.exists("test.db"):
            os.remove("test.db")
        print("✓ Test cleanup successful")
    except Exception as e:
        print(f"Warning: Test cleanup failed: {e}")
    
    print("\nAll database abstraction tests passed!")
    return True


if __name__ == "__main__":
    # Run the test
    success = asyncio.run(test_database_abstraction())
    if not success:
        sys.exit(1)