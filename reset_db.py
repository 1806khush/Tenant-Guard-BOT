import mysql.connector
import os
from dotenv import load_dotenv

def reset_database():
    """
    Simple script to completely reset the database.
    This will DELETE ALL DATA and recreate the schema.
    """
    confirm = input("\nType 'DELETE' to confirm: ")
    
    if confirm != "DELETE":
        print("\nCancelled. Database was NOT modified.")
        return
    
    # Load environment variables
    load_dotenv()
    
    # Get credentials
    host = os.getenv('MYSQL_HOST', 'localhost')
    port = int(os.getenv('MYSQL_PORT', 3306))
    user = os.getenv('MYSQL_USER', 'root')
    password = os.getenv('MYSQL_PASSWORD', '')
    database = os.getenv('MYSQL_DATABASE', 'tenantguard_db')
    
    if not password:
        print("Error: MYSQL_PASSWORD not found in .env file")
        print("\nPlease add your MySQL password to .env file:")
        print("MYSQL_PASSWORD=your_password_here")
        return
    
    try:
        # Step 1: Connect to MySQL server (without database)
        print(f"\nConnecting to MySQL at {host}:{port}...")
        conn = mysql.connector.connect(
            host=host,
            port=port,
            user=user,
            password=password
        )
        cursor = conn.cursor()
        print("Connected to MySQL server")
        
        # Step 2: Drop the database
        print(f"\nDropping database '{database}'...")
        cursor.execute(f"DROP DATABASE IF EXISTS {database}")
        print("Database dropped")
        
        # Step 3: Create fresh database
        print(f"\nCreating database '{database}'...")
        cursor.execute(f"CREATE DATABASE {database}")
        print("Database created")
        
        # Step 4: Use the database
        cursor.execute(f"USE {database}")
        
        # Step 5: Read and execute schema.sql
        
        try:
            with open('schema.sql', 'r', encoding='utf-8') as f:
                schema_sql = f.read()
            
            # Split and execute each statement
            statements = schema_sql.split(';')
            for statement in statements:
                statement = statement.strip()
                if statement:
                    try:
                        cursor.execute(statement)
                    except mysql.connector.Error as e:
                        # Ignore "already exists" errors
                        if "already exists" not in str(e).lower():
                            print(f"   ⚠ Note: {e}")
            
            print("Schema loaded")
            
        except FileNotFoundError:
            print("Error: schema.sql file not found!")
            print("Make sure schema.sql exists in the current directory.")
            return
        
        # Step 6: Create a test admin user
        print(f"\nCreating admin user...")
        
        # Use bcrypt to hash password
        from werkzeug.security import generate_password_hash
        admin_password = generate_password_hash("admin123")
        
        cursor.execute("""
            INSERT INTO users (email, name, password_hash, is_admin) 
            VALUES (%s, %s, %s, %s)
        """, ("admin@tenantguard.com", "Admin User", admin_password, True))
        
        # Create a test regular user
        test_password = generate_password_hash("test123")
        cursor.execute("""
            INSERT INTO users (email, name, password_hash, is_admin) 
            VALUES (%s, %s, %s, %s)
        """, ("test@example.com", "Test User", test_password, False))
        
        conn.commit()
        
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        
        cursor.execute("SELECT COUNT(*) as user_count FROM users")
        user_count = cursor.fetchone()[0]
        print(f"Test users created: {user_count}")
        
        
        # Close connections
        cursor.close()
        conn.close()
        
    except mysql.connector.Error as e:
        print(f"\nMySQL Error: {e}")
        print("\nPossible solutions:")
        print("1. Check if MySQL is running")
        print("2. Verify MySQL password in .env file")
        print("3. Check MySQL host and port settings")
        
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    reset_database()