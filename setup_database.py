import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def initialize_system_database():
    host = os.getenv("DB_HOST", "localhost")
    port = os.getenv("DB_PORT", "3306")
    user = os.getenv("DB_USER", "root")
    password = os.getenv("DB_PASSWORD", "")
    database_name = os.getenv("DB_NAME", "sssis_db")

    try:
        print(f"🔄 Connecting to MySQL Server at {host}:{port}...")
        connection = mysql.connector.connect(
            host=host,
            port=port,
            user=user,
            password=password
        )
        
        if connection.is_connected():
            cursor = connection.cursor()
            
            print(f"📁 Checking for database '{database_name}'...")
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {database_name}")
            cursor.execute(f"USE {database_name}")
            
            cursor.execute("SHOW TABLES")
            tables = cursor.fetchall()
            
            if len(tables) > 0:
                print(f"✅ Database '{database_name}' is already fully set up and has tables. Skipping import to protect data.")
            else:
                sql_file_path = 'defaultdb.sql'
                if os.path.exists(sql_file_path):
                    print(f"🏗️ Building tables from '{sql_file_path}'...")
                    with open(sql_file_path, 'r', encoding='utf-8') as file:
                        sql_script = file.read()
                    
                    for result in cursor.execute(sql_script, multi=True):
                        pass 
                    print("✨ Success! Database structure created.")
                    
                    print("👑 Creating default Admin account...")
                    admin_query = """
                        INSERT INTO USER (username, email, password, role, status)
                        VALUES ('admin', 'admin@sssis.edu', 'admin123', 'admin', 'verified')
                    """
                    cursor.execute(admin_query)
                    connection.commit()
                    print("✅ Default Admin created. (Username: admin | Password: admin123)")
                    
                else:
                    print(f"❌ Error: Could not find '{sql_file_path}'. Please ensure it is in the same folder.")

    except Error as e:
        print(f"❌ Database Error: {e}")
    finally:
        if 'connection' in locals() and connection.is_connected():
            cursor.close()
            connection.close()
            print("🔌 Connection closed.\n")

if __name__ == "__main__":
    print("="*50)
    print("S.S.S.I.S - Automated Database Installer")
    print("="*50)
    initialize_system_database()