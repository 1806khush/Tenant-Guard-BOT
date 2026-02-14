import mysql.connector
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


# Get MySQL credentials from .env
MYSQL_HOST = os.getenv('MYSQL_HOST', 'localhost')
MYSQL_PORT = int(os.getenv('MYSQL_PORT', 3306))
MYSQL_USER = os.getenv('MYSQL_USER', 'root')
MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', '')

if not MYSQL_PASSWORD:
    exit(1)

try:
    # Step 1: Connect to MySQL server (without database)
    print("\nConnecting to MySQL server...")
    conn = mysql.connector.connect(
        host=MYSQL_HOST,
        port=MYSQL_PORT,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD
    )
    cursor = conn.cursor()
    print("Connected to MySQL server")

    # Step 2: Create database
    cursor.execute("CREATE DATABASE IF NOT EXISTS tenantguard_db")

    # Step 3: Use the database
    cursor.execute("USE tenantguard_db")

    # Step 4: Read and execute schema.sql
    with open('schema.sql', 'r', encoding='utf-8') as f:
        schema_sql = f.read()

    # Split by semicolons and execute each statement
    statements = schema_sql.split(';')
    executed = 0
    
    for statement in statements:
        statement = statement.strip()
        if statement:
            try:
                cursor.execute(statement)
                executed += 1
            except mysql.connector.Error as e:
                # Skip warnings about already existing items
                if "already exists" not in str(e).lower():
                    print(f"Warning: {e}")

    conn.commit()

    # Step 5: Verify tables
    cursor.execute("SHOW TABLES")
    tables = cursor.fetchall()
    
    if tables:
        print("Database ready! Tables created:")
        for table in tables:
            print(f"   • {table[0]}")
    else:
        print("No tables found!")

    # Close connection
    cursor.close()
    conn.close()

except mysql.connector.Error as e:
    exit(1)
    
except FileNotFoundError:
    exit(1)
    
except Exception as e:
    exit(1)