#!/usr/bin/env python3
"""
Test script to check database connectivity
"""
import sys
import os
from urllib.parse import quote_plus

# Add the app directory to path
sys.path.insert(0, os.path.dirname(__file__))

try:
    from app.core.config import settings
    from sqlalchemy import create_engine, text
    import psycopg2
except ImportError as e:
    print(f"❌ Error importing modules: {e}")
    print("Make sure you're in the project directory and dependencies are installed.")
    sys.exit(1)

def test_connection():
    """Test database connection"""
    print("=" * 60)
    print("🔍 Testing Database Connection")
    print("=" * 60)
    print()
    
    # Display connection info (masked password)
    db_url = settings.DATABASE_URL
    if '@' in db_url:
        parts = db_url.split('@')
        if len(parts) == 2:
            masked_url = parts[0].split(':')[0] + ':***@' + parts[1]
            print(f"📋 Database URL: {masked_url}")
    else:
        print(f"📋 Database URL: {db_url[:50]}...")
    
    print()
    print("Testing connection...")
    print("-" * 60)
    
    try:
        # Test with SQLAlchemy
        print("1️⃣  Testing with SQLAlchemy...")
        engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)
        
        with engine.connect() as connection:
            result = connection.execute(text("SELECT version();"))
            version = result.fetchone()[0]
            print(f"   ✅ SQLAlchemy connection successful!")
            print(f"   📊 PostgreSQL version: {version}")
        
        # Test with psycopg2 directly
        print()
        print("2️⃣  Testing with psycopg2...")
        conn = psycopg2.connect(settings.DATABASE_URL)
        cursor = conn.cursor()
        cursor.execute("SELECT current_database(), current_user;")
        db_name, db_user = cursor.fetchone()
        print(f"   ✅ psycopg2 connection successful!")
        print(f"   📊 Database: {db_name}")
        print(f"   👤 User: {db_user}")
        cursor.close()
        conn.close()
        
        print()
        print("=" * 60)
        print("✅ SUCCESS: Database connection is working!")
        print("=" * 60)
        return True
        
    except psycopg2.OperationalError as e:
        print()
        print("=" * 60)
        print("❌ CONNECTION FAILED")
        print("=" * 60)
        print()
        error_msg = str(e)
        
        if "could not translate host name" in error_msg:
            print("🔴 Issue: DNS resolution failed")
            print("   → The database hostname cannot be resolved")
            print("   → Check if the endpoint is correct")
        elif "Connection refused" in error_msg:
            print("🔴 Issue: Connection refused")
            print("   → The database is not accepting connections")
            print("   → Possible causes:")
            print("     1. Database is not publicly accessible")
            print("     2. Security group is blocking your IP")
            print("     3. Database is not running")
        elif "timeout" in error_msg.lower():
            print("🔴 Issue: Connection timeout")
            print("   → Network connectivity issue")
            print("   → Check firewall/security group settings")
        elif "password authentication failed" in error_msg:
            print("🔴 Issue: Authentication failed")
            print("   → Username or password is incorrect")
        else:
            print(f"🔴 Error: {error_msg}")
        
        print()
        print("💡 Solutions:")
        print("   1. Make RDS publicly accessible (AWS Console → Modify)")
        print("   2. Update security group to allow your IP")
        print("   3. Check NETWORK_SETUP.md for detailed instructions")
        print()
        return False
        
    except Exception as e:
        print()
        print("=" * 60)
        print("❌ UNEXPECTED ERROR")
        print("=" * 60)
        print(f"Error: {type(e).__name__}: {e}")
        print()
        return False

if __name__ == "__main__":
    success = test_connection()
    sys.exit(0 if success else 1)

