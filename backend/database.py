import os
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def get_db_connection():
    """Get database connection"""
    try:
        host = os.getenv('DB_HOST', 'localhost')
        user = os.getenv('DB_USER', 'root')
        password = os.getenv('DB_PASSWORD', '')
        database = os.getenv('DB_NAME', 'prompthub')
        
        if password == '':
            connection = mysql.connector.connect(
                host=host,
                user=user,
                database=database
            )
        else:
            connection = mysql.connector.connect(
                host=host,
                user=user,
                password=password,
                database=database
            )
        
        return connection
        
    except Error as e:
        print(f"❌ Error connecting to database: {e}")
        return None

def init_database():
    """Initialize database and tables"""
    try:
        print("🔄 Initializing database...")
        
        # Get connection parameters
        host = os.getenv('DB_HOST', 'localhost')
        user = os.getenv('DB_USER', 'root')
        password = os.getenv('DB_PASSWORD', '')
        database = os.getenv('DB_NAME', 'prompthub')
        
        # Connect to MySQL server (without database)
        if password == '':
            connection = mysql.connector.connect(
                host=host,
                user=user
            )
        else:
            connection = mysql.connector.connect(
                host=host,
                user=user,
                password=password
            )
        
        cursor = connection.cursor()
        
        # Create database if not exists
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {database}")
        cursor.execute(f"USE {database}")
        
        # Create prompts table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS prompts (
                id INT AUTO_INCREMENT PRIMARY KEY,
                title VARCHAR(255) NOT NULL,
                content TEXT NOT NULL,
                category VARCHAR(100),
                tags TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            )
        """)
        
        connection.commit()
        print("✅ Database initialized successfully!")
        
        # Insert sample data if table is empty
        cursor.execute("SELECT COUNT(*) FROM prompts")
        count = cursor.fetchone()[0]
        
        if count == 0:
            sample_prompts = [
                ("Creative Story", "Write a story about a time traveler", "Creative", "story, time"),
                ("Code Helper", "Explain this Python function", "Programming", "python, code"),
                ("Email Template", "Write a professional email", "Business", "email, professional")
            ]
            
            for title, content, category, tags in sample_prompts:
                cursor.execute(
                    "INSERT INTO prompts (title, content, category, tags) VALUES (%s, %s, %s, %s)",
                    (title, content, category, tags)
                )
            
            connection.commit()
            print(f"✅ Added {len(sample_prompts)} sample prompts")
        
        cursor.close()
        connection.close()
        return True
        
    except Error as e:
        print(f"❌ Error initializing database: {e}")
        return False

# Test the functions if run directly
if __name__ == "__main__":
    print("Testing database functions...")
    
    # First initialize the database
    print("\nInitializing database...")
    if init_database():
        print("✅ Database initialization successful!")
    else:
        print("❌ Database initialization failed")
    
    # Then test connection
    print("\nTesting connection...")
    conn = get_db_connection()
    if conn:
        print("✅ Connection test passed!")
        conn.close()
    else:
        print("❌ Connection test failed!")