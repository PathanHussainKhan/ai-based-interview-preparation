import sys
import os
import pymysql
from config import Config

def init_mysql_database():
    print("=" * 60)
    print("      AI INTERVIEW PREPARATION SYSTEM - DATABASE SETUP      ")
    print("=" * 60)
    
    print(f"\n[1/3] Connecting to MySQL Host: {Config.MYSQL_HOST}:{Config.MYSQL_PORT} (User: '{Config.MYSQL_USER}')...")
    
    try:
        # Step 1: Connect to MySQL server without specifying database to create it if missing
        connection = pymysql.connect(
            host=Config.MYSQL_HOST,
            port=int(Config.MYSQL_PORT),
            user=Config.MYSQL_USER,
            password=Config.MYSQL_PASSWORD,
            autocommit=True
        )
        print("  ✓ Connected to MySQL server successfully!")
        
        # Step 2: Create Database if not exists
        with connection.cursor() as cursor:
            db_name = Config.MYSQL_DB
            print(f"\n[2/3] Ensuring MySQL database '{db_name}' exists...")
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
            print(f"  ✓ Database '{db_name}' is ready!")
        
        connection.close()
        
        # Step 3: Initialize Tables with Flask-SQLAlchemy
        print(f"\n[3/3] Creating tables (users, interview_sessions, interview_questions)...")
        from app import app, db
        from models import User
        
        with app.app_context():
            db.create_all()
            print("  ✓ All MySQL database tables created successfully!")
            
            # Check if default test user exists
            demo_user = User.query.filter_by(username='demouser').first()
            if not demo_user:
                demo_user = User(
                    username='demouser',
                    email='demo@prep-ai.org',
                    target_role='Python Developer',
                    experience_level='Mid Level'
                )
                demo_user.set_password('password123')
                db.session.add(demo_user)
                db.session.commit()
                print("  ✓ Seeded default candidate account: Username 'demouser' | Password 'password123'")
        
        print("\n============================================================")
        print("🎉 SUCCESS: MySQL Database connection & schema setup complete!")
        print("You can now launch the web application with: python app.py")
        print("============================================================")
        return True

    except pymysql.MySQLError as err:
        print(f"\n❌ MySQL Connection Error: {err}")
        print("\n💡 Troubleshooting Tips:")
        print(" 1. Make sure your MySQL Server service is running (e.g. via XAMPP, WAMP, or Windows Services).")
        print(" 2. Check your credentials in '.env' file (MYSQL_USER, MYSQL_PASSWORD, MYSQL_HOST, MYSQL_PORT).")
        print(" 3. If MySQL is not installed, the app will automatically fall back to SQLite ('interview_prep.db').")
        return False
    except Exception as e:
        print(f"\n❌ Setup Exception: {e}")
        return False

if __name__ == '__main__':
    init_mysql_database()
