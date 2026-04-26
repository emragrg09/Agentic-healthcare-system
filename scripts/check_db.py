import os
import psycopg2
from dotenv import load_dotenv

load_dotenv(".env.local")

try:
    conn = psycopg2.connect(os.getenv("DATABASE_URL"))
    cur = conn.cursor()
    
    # Get all tables
    cur.execute("""
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'public'
    """)
    tables = cur.fetchall()
    
    print("--- TABLES IN DATABASE ---")
    for table in tables:
        table_name = table[0]
        print(f"\nTable: {table_name}")
        
        # Get columns for each table
        cur.execute("""
            SELECT column_name, data_type 
            FROM information_schema.columns 
            WHERE table_name = %s
        """, (table_name,))
        columns = cur.fetchall()
        for col in columns:
            print(f"  - {col[0]} ({col[1]})")
            
    cur.close()
    conn.close()
except Exception as e:
    print(f"Error: {e}")
