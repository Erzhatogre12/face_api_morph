#!/usr/bin/env python3
"""
Database setup script for Face Morph API
"""
import psycopg2
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Database configuration
DB_NAME = os.getenv("DB_NAME", "postgres")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASS = os.getenv("DB_PASS", "postgres")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")

def setup_database():
    """Create database tables and setup schema."""
    conn = None
    try:
        print("🔗 Connecting to PostgreSQL database...")
        conn = psycopg2.connect(
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASS,
            host=DB_HOST,
            port=DB_PORT
        )
        
        cur = conn.cursor()
        
        print("📋 Reading database schema...")
        with open('database_schema.sql', 'r') as f:
            schema_sql = f.read()
        
        print("🏗️  Creating tables and indexes...")
        cur.execute(schema_sql)
        conn.commit()
        
        print("✅ Database setup completed successfully!")
        
        # Check if tables were created
        cur.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public' 
            AND table_name IN ('heroes', 'user_comparisons');
        """)
        
        tables = cur.fetchall()
        print(f"📊 Created tables: {[table[0] for table in tables]}")
        
        cur.close()
        
    except psycopg2.Error as e:
        print(f"❌ Database error: {e}")
        if conn:
            conn.rollback()
    except FileNotFoundError:
        print("❌ database_schema.sql file not found!")
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        if conn:
            conn.close()

def migrate_existing_heroes():
    """Migrate existing heroes from old schema to new schema with image storage."""
    conn = None
    try:
        conn = psycopg2.connect(
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASS,
            host=DB_HOST,
            port=DB_PORT
        )
        
        cur = conn.cursor()
        
        # Check if old heroes table exists without image_data column
        cur.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name='heroes' AND column_name='image_data';
        """)
        
        if not cur.fetchone():
            print("🔄 Migrating existing heroes table...")
            
            # Add image_data column if it doesn't exist
            cur.execute("ALTER TABLE heroes ADD COLUMN IF NOT EXISTS image_data BYTEA;")
            
            # Add other missing columns
            cur.execute("ALTER TABLE heroes ADD COLUMN IF NOT EXISTS created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP;")
            cur.execute("ALTER TABLE heroes ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP;")
            
            conn.commit()
            print("✅ Migration completed!")
        else:
            print("✅ Heroes table already has the correct schema.")
            
        cur.close()
        
    except Exception as e:
        print(f"❌ Migration error: {e}")
        if conn:
            conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    print("🚀 Setting up Face Morph API database...")
    setup_database()
    migrate_existing_heroes()
    print("🎉 Database setup complete!")
    print("")
    print("Next steps:")
    print("1. Run: ./setup_venv.sh (if not already done)")
    print("2. Run: ./start_server.sh")
    print("3. Visit: http://localhost:8000/api/docs")