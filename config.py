import os

# Load .env file manually if python-dotenv is not installed
env_file = os.path.join(os.path.dirname(__file__), '.env')
if os.path.exists(env_file):
    with open(env_file, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, val = line.split('=', 1)
                os.environ.setdefault(key.strip(), val.strip())

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'ai-interview-prep-secret-key-2026-hyper-secure')
    
    # Primary MySQL DB URI configuration
    MYSQL_USER = os.environ.get('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', 'root')
    MYSQL_HOST = os.environ.get('MYSQL_HOST', 'localhost')
    MYSQL_PORT = os.environ.get('MYSQL_PORT', '3306')
    MYSQL_DB = os.environ.get('MYSQL_DB', 'ai_interview_db')
    
    # MySQL Database URI
    MYSQL_URI = f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}"
    
    # SQLite Fallback URI
    SQLITE_URI = 'sqlite:///' + os.path.join(os.path.abspath(os.path.dirname(__file__)), 'interview_prep.db')
    
    # Use MYSQL_URI if USE_MYSQL env var is true, or check availability
    USE_MYSQL = os.environ.get('USE_MYSQL', 'true').lower() in ('true', '1', 'yes')
    
    SQLALCHEMY_DATABASE_URI = MYSQL_URI if USE_MYSQL else SQLITE_URI
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Optional Gemini AI API Key
    GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', '')
