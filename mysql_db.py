import mysql.connector
from mysql.connector import pooling
from config import config

class Database:
    """MySQL Database handler with connection pooling and auto-setup"""
    
    _pool = None
    
    def __init__(self):
        """Initialize connection pool if not already created"""
        if Database._pool is None:
            # First, ensure database exists
            self._ensure_database_exists()
            
            try:
                Database._pool = pooling.MySQLConnectionPool(
                    pool_name="tenantguard_pool",
                    pool_size=5,
                    pool_reset_session=True,
                    host=config.MYSQL_HOST,
                    port=config.MYSQL_PORT,
                    user=config.MYSQL_USER,
                    password=config.MYSQL_PASSWORD,
                    database=config.MYSQL_DATABASE,
                    autocommit=True
                )
                print("MySQL Connection Pool Created")
            except mysql.connector.Error as e:
                print(f"Database connection error: {e}")
                raise
    
    def _ensure_database_exists(self):
        """Create database if it doesn't exist"""
        try:
            # Connect without specifying database
            conn = mysql.connector.connect(
                host=config.MYSQL_HOST,
                port=config.MYSQL_PORT,
                user=config.MYSQL_USER,
                password=config.MYSQL_PASSWORD
            )
            cursor = conn.cursor()
            
            # Create database if not exists
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {config.MYSQL_DATABASE}")
            print(f"Database '{config.MYSQL_DATABASE}' ready")
            
            # Now create tables if they don't exist
            cursor.execute(f"USE {config.MYSQL_DATABASE}")
            
            # Check if tables exist
            cursor.execute("SHOW TABLES")
            tables = cursor.fetchall()
            
            if not tables:
                print("ðŸ“‹ No tables found, loading schema...")
                self._load_schema(cursor)
            
            cursor.close()
            conn.close()
            
        except mysql.connector.Error as e:
            print(f"Error ensuring database exists: {e}")
            raise
    
    def _load_schema(self, cursor):
        """Load schema from schema.sql file"""
        try:
            with open('schema.sql', 'r', encoding='utf-8') as f:
                schema_sql = f.read()
            
            # Split and execute statements
            statements = schema_sql.split(';')
            for statement in statements:
                statement = statement.strip()
                if statement:
                    try:
                        cursor.execute(statement)
                    except mysql.connector.Error as e:
                        # Ignore warnings about existing items
                        if "already exists" not in str(e).lower():
                            print(f"Schema warning: {e}")
            
            print("Schema loaded successfully")
            
        except FileNotFoundError:
            print("Warning: schema.sql not found, tables must be created manually")
        except Exception as e:
            print(f"Warning loading schema: {e}")
    
    def get_connection(self):
        """Get a connection from the pool"""
        try:
            return Database._pool.get_connection()
        except mysql.connector.Error as e:
            print(f"Error getting connection from pool: {e}")
            raise
    
    def execute_query(self, query, params=None):
        """
        Execute INSERT, UPDATE, DELETE queries
        Returns lastrowid for INSERT queries
        """
        conn = None
        cursor = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(query, params or ())
            last_id = cursor.lastrowid
            return last_id
        except mysql.connector.Error as e:
            print(f"Execute query error: {e}")
            print(f"Query: {query}")
            print(f"Params: {params}")
            raise
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()
    
    def fetch_query(self, query, params=None):
        """
        Execute SELECT queries
        Returns list of dictionaries
        """
        conn = None
        cursor = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute(query, params or ())
            results = cursor.fetchall()
            return results
        except mysql.connector.Error as e:
            print(f"Fetch query error: {e}")
            print(f"Query: {query}")
            print(f"Params: {params}")
            raise
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()
    
    def disconnect(self):
        """Close all connections in the pool"""
        # Connection pools handle cleanup automatically
        # This method is kept for compatibility
        pass

# Create a singleton instance
db = Database()