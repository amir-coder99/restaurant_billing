# restaurant_billing/utils/db_utils.py
import sqlite3
import os

def init_db():
    """Initialize database and create tables if they don't exist"""
    # Create the 'db' directory if it doesn't exist
    if not os.path.exists('db'):
        os.makedirs('db')
    
    db_path = os.path.join('db', 'restaurant.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create menu table if it doesn't exist
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS menu (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            gst REAL NOT NULL
        )
    ''')
    
    # Create orders table if it doesn't exist
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_type TEXT NOT NULL,
            subtotal REAL NOT NULL,
            discount REAL NOT NULL,
            gst_amount REAL NOT NULL,
            total REAL NOT NULL,
            payment_method TEXT NOT NULL,
            datetime TEXT NOT NULL
        )
    ''')
    
    # Create order_items table if it doesn't exist
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            item_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            gst REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders (id),
            FOREIGN KEY (item_id) REFERENCES menu (id)
        )
    ''')
    
    # Insert sample menu items if table is empty
    cursor.execute("SELECT COUNT(*) FROM menu")
    if cursor.fetchone()[0] == 0:
        sample_menu = [
            ('Margherita Pizza', 'Main Course', 12.99, 5.0),
            ('Pepperoni Pizza', 'Main Course', 13.90, 5.0),
            ('Cesar Salad', 'Appetizer', 8.99, 3.0),
            ('Garlic Bread', 'Appetizer', 5.99, 3.0),
            ('Chocolate Cake', 'Dessert', 6.99, 12.0),
            ('Ice Cream', 'Dessert', 4.99, 12.0),
            ('Coffee', 'Beverage', 1.99, 12.0),
            ('Soft Drink', 'Beverage', 1.99, 12.0)
        ]
        cursor.executemany(
            "INSERT INTO menu (name, category, price, gst) VALUES (?, ?, ?, ?)",
            sample_menu
        )
    
    conn.commit()
    return conn, cursor

def load_menu_items(cursor):
    """Load menu items from database"""
    cursor.execute("SELECT id, name, category, price, gst FROM menu")
    return cursor.fetchall()

def save_order(conn, cursor, order_data, order_items):
    """Save order to database"""
    # Save order
    cursor.execute(
        "INSERT INTO orders (order_type, subtotal, discount, gst_amount, total, payment_method, datetime) VALUES (?, ?, ?, ?, ?, ?, ?)",
        order_data
    )
    order_id = cursor.lastrowid
    
    # Save order items
    for item in order_items:
        cursor.execute(
            "INSERT INTO order_items (order_id, item_id, quantity, price, gst) VALUES (?, ?, ?, ?, ?)",
            (order_id, item['id'], item['quantity'], item['price'], item['gst'])
        )
    
    conn.commit()
    return order_id

def get_sales_data(cursor, start_date, end_date):
    """Get sales data for a specific date range"""
    cursor.execute(
        "SELECT * FROM orders WHERE datetime BETWEEN ? AND ? ORDER BY datetime",  
        (start_date, end_date)
    )
    return cursor.fetchall()

def get_most_sold_items(cursor, start_date=None, end_date=None):
    """Get most sold items for a specific date range"""
    if start_date and end_date:
        cursor.execute('''
            SELECT m.name, m.category, SUM(oi.quantity) as total_quantity,  
                    SUM(oi.quantity * oi.price) as total_revenue
            FROM order_items oi
            JOIN menu m ON oi.item_id = m.id
            JOIN orders o ON oi.order_id = o.id
            WHERE o.datetime BETWEEN ? AND ?
            GROUP BY oi.item_id
            ORDER BY total_quantity DESC
        ''', (start_date, end_date))
    else:
        cursor.execute('''
            SELECT m.name, m.category, SUM(oi.quantity) as total_quantity,  
                    SUM(oi.quantity * oi.price) as total_revenue
            FROM order_items oi
            JOIN menu m ON oi.item_id = m.id
            GROUP BY oi.item_id
            ORDER BY total_quantity DESC
        ''')
    
    return cursor.fetchall()

# Add these functions to db_utils.py

def get_daily_sales(cursor, date):
    """Get daily sales report"""
    start_date = f"{date} 00:00:00"
    end_date = f"{date} 23:59:59"
    
    cursor.execute(
        "SELECT COUNT(*) as total_orders, SUM(total) as total_revenue FROM orders WHERE datetime BETWEEN ? AND ?",
        (start_date, end_date)
    )
    return cursor.fetchone()

def get_weekly_sales(cursor, start_date, end_date):
    """Get weekly sales report"""
    cursor.execute(
        "SELECT COUNT(*) as total_orders, SUM(total) as total_revenue FROM orders WHERE datetime BETWEEN ? AND ?",
        (f"{start_date} 00:00:00", f"{end_date} 23:59:59")
    )
    return cursor.fetchone()

def get_monthly_sales(cursor, year, month):
    """Get monthly sales report"""
    if month == 12:
        next_month = 1
        next_year = year + 1
    else:
        next_month = month + 1
        next_year = year
    
    start_date = f"{year}-{month:02d}-01 00:00:00"
    end_date = f"{next_year}-{next_month:02d}-01 00:00:00"
    
    cursor.execute(
        "SELECT COUNT(*) as total_orders, SUM(total) as total_revenue FROM orders WHERE datetime BETWEEN ? AND ?",
        (start_date, end_date)
    )
    return cursor.fetchone()