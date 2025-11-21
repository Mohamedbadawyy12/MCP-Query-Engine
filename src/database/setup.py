import sqlite3
import os
from datetime import date, timedelta
import random
import sys
# Add project root to sys.path to allow imports from src
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from src.config import Config

# Ensure Config is loaded/validated if needed, 
# but for setup we might just use the path directly or rely on Config.DB_PATH

def create_connection():
    """Create a database connection to the SQLite database."""
    conn = None
    try:
        # Config.DB_PATH should be relative to project root or absolute.
        # If running from root via `python -m src.database.setup`, it works.
        conn = sqlite3.connect(Config.DB_PATH)
        print(f"Connected to {Config.DB_PATH}")
    except sqlite3.Error as e:
        print(e)
    return conn

def create_tables(conn):
    """Create products and sales tables."""
    create_products_sql = """
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        price REAL NOT NULL,
        category TEXT NOT NULL
    );
    """

    create_sales_sql = """
    CREATE TABLE IF NOT EXISTS sales (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL,
        sale_date TEXT NOT NULL,
        FOREIGN KEY (product_id) REFERENCES products (id)
    );
    """

    try:
        c = conn.cursor()
        c.execute(create_products_sql)
        c.execute(create_sales_sql)
        print("Tables created successfully.")
    except sqlite3.Error as e:
        print(e)

def seed_data(conn):
    """Seed the database with dummy data."""
    products = [
        ("Laptop Pro", 1200.00, "Electronics"),
        ("Smartphone X", 800.00, "Electronics"),
        ("Wireless Headphones", 150.00, "Electronics"),
        ("Coffee Maker", 80.00, "Home Appliances"),
        ("Blender", 45.00, "Home Appliances"),
        ("Running Shoes", 120.00, "Sports"),
        ("Yoga Mat", 25.00, "Sports"),
        ("Office Chair", 200.00, "Furniture"),
        ("Desk Lamp", 35.00, "Furniture"),
        ("Gaming Mouse", 60.00, "Electronics")
    ]

    c = conn.cursor()
    
    # Check if data exists
    c.execute("SELECT count(*) FROM products")
    if c.fetchone()[0] > 0:
        print("Data already exists. Skipping seed.")
        return

    c.executemany("INSERT INTO products (name, price, category) VALUES (?, ?, ?)", products)
    print(f"Inserted {len(products)} products.")

    # Get product IDs
    c.execute("SELECT id FROM products")
    product_ids = [row[0] for row in c.fetchall()]

    sales = []
    start_date = date.today() - timedelta(days=30)
    
    for _ in range(30): # Generate 30 sales
        p_id = random.choice(product_ids)
        qty = random.randint(1, 3)
        s_date = start_date + timedelta(days=random.randint(0, 30))
        sales.append((p_id, qty, s_date.strftime("%Y-%m-%d")))

    c.executemany("INSERT INTO sales (product_id, quantity, sale_date) VALUES (?, ?, ?)", sales)
    print(f"Inserted {len(sales)} sales records.")
    
    conn.commit()

def main():
    # Optional: Clean start logic if needed, but be careful not to delete prod data in real scenarios.
    # if os.path.exists(Config.DB_PATH):
    #     os.remove(Config.DB_PATH) 
    #     print("Removed existing database.")

    conn = create_connection()
    if conn is not None:
        create_tables(conn)
        seed_data(conn)
        conn.close()
    else:
        print("Error! cannot create the database connection.")

if __name__ == '__main__':
    main()
