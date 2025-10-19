import sqlite3
import pandas as pd
from config import DATABASE_CONFIG # Import the correct config name

DB_PATH = DATABASE_CONFIG['path'] # Using the path defined in your config.py

def create_connection():
    """Create a database connection to the SQLite database specified by DB_PATH"""
    conn = None
    try:
        conn = sqlite3.connect(DB_PATH)
        return conn
    except sqlite3.Error as e:
        print(f"Error connecting to database at {DB_PATH}: {e}")
        return None

def initialize_inventory_db():
    """Create the inventory table if it does not exist and insert sample data."""
    conn = create_connection()
    if conn is not None:
        try:
            cursor = conn.cursor()
            # ID is set to INTEGER PRIMARY KEY AUTOINCREMENT
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS inventory (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_name TEXT NOT NULL,
                    category TEXT NOT NULL,
                    quantity INTEGER NOT NULL,
                    unit_cost REAL NOT NULL,
                    expiration_date TEXT
                )
            """)
            conn.commit()
            
            # Check if table is empty and insert sample data
            cursor.execute("SELECT COUNT(*) FROM inventory")
            if cursor.fetchone()[0] == 0:
                sample_data = [
                    ('Cat Vaccine (FVRCP)', 'Vaccines', 50, 25.50, '2026-10-01'),
                    ('Amoxicillin 500mg', 'Medication', 120, 0.75, '2025-12-31'),
                    ('Disposable Syringes (3ml)', 'Consumables', 500, 0.10, 'N/A'),
                    ('Surgical Gloves (Pair)', 'Consumables', 20, 1.50, '2026-06-01') # Low Stock Example
                ]
                cursor.executemany("""
                    INSERT INTO inventory (product_name, category, quantity, unit_cost, expiration_date) 
                    VALUES (?, ?, ?, ?, ?)
                """, sample_data)
                conn.commit()
                print("✅ Inventory table created and sample data inserted.")
            
        except sqlite3.Error as e:
            print(f"Error during inventory database initialization: {e}")
        finally:
            if conn:
                conn.close()

# --- Public Functions for inventory_manager.py ---

def get_all_inventory():
    """The missing function: Fetches all inventory items and returns as a Pandas DataFrame."""
    conn = create_connection()
    if conn is not None:
        try:
            df = pd.read_sql_query("SELECT id AS ID, product_name AS 'Product Name', category AS Category, quantity AS Quantity, unit_cost AS 'Unit Cost (R$)', expiration_date AS 'Expiration Date' FROM inventory", conn)
            return df
        except sqlite3.Error as e:
            print(f"Error fetching inventory: {e}")
            return pd.DataFrame()
        finally:
            conn.close()
    return pd.DataFrame()

def add_inventory_item(data):
    """Adds a new item to the inventory."""
    conn = create_connection()
    if conn is not None:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO inventory (product_name, category, quantity, unit_cost, expiration_date) 
                VALUES (?, ?, ?, ?, ?)
            """, (data['Product Name'], data['Category'], data['Quantity'], data['Unit Cost (R$)'], data['Expiration Date']))
            conn.commit()
        except sqlite3.Error as e:
            print(f"Error adding inventory item: {e}")
            raise
        finally:
            conn.close()

def update_inventory_item(item_id, data):
    """Updates an existing inventory item."""
    conn = create_connection()
    if conn is not None:
        try:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE inventory 
                SET product_name = ?, category = ?, quantity = ?, unit_cost = ?, expiration_date = ? 
                WHERE id = ?
            """, (data['Product Name'], data['Category'], data['Quantity'], data['Unit Cost (R$)'], data['Expiration Date'], item_id))
            conn.commit()
        except sqlite3.Error as e:
            print(f"Error updating inventory item: {e}")
            raise
        finally:
            conn.close()

def delete_inventory_item(item_id):
    """Deletes an item from the inventory."""
    conn = create_connection()
    if conn is not None:
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM inventory WHERE id = ?", (item_id,))
            conn.commit()
        except sqlite3.Error as e:
            print(f"Error deleting inventory item: {e}")
            raise
        finally:
            conn.close()

# Initialize the database when the module is imported
initialize_inventory_db()

# NOTE: The inventory_manager.py page uses ID, Product Name, Category, Quantity, Unit Cost (R$), and Expiration Date.
# The column aliases used in get_all_inventory() match these requirements.
