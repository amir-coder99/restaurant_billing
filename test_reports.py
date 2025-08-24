# test_reports.py
import os
import sqlite3
from datetime import datetime, timedelta

# Test database connection
def test_database():
    try:
        conn = sqlite3.connect('db/restaurant.db')
        cursor = conn.cursor()
        
        # Check if tables exist
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        print("Tables in database:", tables)
        
        # Check if there are orders
        cursor.execute("SELECT COUNT(*) FROM orders")
        order_count = cursor.fetchone()[0]
        print("Number of orders:", order_count)
        
        # Check if there are menu items
        cursor.execute("SELECT COUNT(*) FROM menu")
        menu_count = cursor.fetchone()[0]
        print("Number of menu items:", menu_count)
        
        conn.close()
        return True
    except Exception as e:
        print("Database error:", e)
        return False

# Test directory permissions
def test_directories():
    try:
        # Create reports directory if it doesn't exist
        reports_dir = os.path.join('data', 'reports')
        if not os.path.exists(reports_dir):
            os.makedirs(reports_dir)
        
        # Test file creation
        test_file = os.path.join(reports_dir, 'test_file.txt')
        with open(test_file, 'w') as f:
            f.write("Test content")
        
        # Clean up
        if os.path.exists(test_file):
            os.remove(test_file)
        
        print("Directory permissions: OK")
        return True
    except Exception as e:
        print("Directory error:", e)
        return False

if __name__ == "__main__":
    print("Testing report generation...")
    
    # Test database
    db_ok = test_database()
    
    # Test directories
    dir_ok = test_directories()
    
    if db_ok and dir_ok:
        print("All tests passed! Reports should generate correctly.")
    else:
        print("Some tests failed. Check the errors above.")
