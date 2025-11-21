from mcp.server.fastmcp import FastMCP
import sqlite3
import json
import sys
import os
# Add project root to sys.path to allow imports from src
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from src.config import Config

# Initialize FastMCP server
mcp = FastMCP("Smart Business Analyst")

def get_connection():
    """Establishes a connection to the SQLite database."""
    try:
        conn = sqlite3.connect(Config.DB_PATH)
        return conn
    except sqlite3.Error as e:
        return None

@mcp.tool()
def query_database(sql_query: str) -> str:
    """
    Executes a SQL query against the shop.db database.
    
    Args:
        sql_query: The SQL query string to execute.
        
    Returns:
        A JSON string containing the query results or an error message.
    """
    conn = get_connection()
    if not conn:
        return "Error: Could not connect to database."
    
    try:
        cursor = conn.cursor()
        cursor.execute(sql_query)
        
        # Fetch all results
        rows = cursor.fetchall()
        
        # Get column names
        column_names = [description[0] for description in cursor.description] if cursor.description else []
        
        # Format results as a list of dictionaries
        results = []
        for row in rows:
            results.append(dict(zip(column_names, row)))
            
        conn.close()
        return json.dumps(results, indent=2)
        
    except sqlite3.Error as e:
        conn.close()
        return f"SQL Error: {str(e)}"
    except Exception as e:
        conn.close()
        return f"Error: {str(e)}"

@mcp.tool()
def get_database_schema() -> str:
    """
    Returns the schema of the database, including table names and columns.
    Crucial for understanding the database structure before querying.
    
    Returns:
        A string description of the database schema.
    """
    conn = get_connection()
    if not conn:
        return "Error: Could not connect to database."
    
    try:
        cursor = conn.cursor()
        
        # Get list of tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        
        schema_summary = ""
        
        for table in tables:
            table_name = table[0]
            schema_summary += f"Table: {table_name}\n"
            
            # Get columns for each table
            cursor.execute(f"PRAGMA table_info({table_name});")
            columns = cursor.fetchall()
            
            for col in columns:
                # col[1] is name, col[2] is type
                schema_summary += f"  - {col[1]} ({col[2]})\n"
            schema_summary += "\n"
            
        conn.close()
        return schema_summary
        
    except sqlite3.Error as e:
        conn.close()
        return f"Error retrieving schema: {str(e)}"

if __name__ == "__main__":
    mcp.run()
