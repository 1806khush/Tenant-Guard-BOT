"""
Configuration Module for TenantGuard
Supports both config.ini and .env formats for flexibility
"""

import os
import configparser
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Application configuration with support for both .ini and .env formats"""
    
    def __init__(self):
        # Check if config.ini exists (legacy support)
        if os.path.exists('config.ini'):
            self._load_from_ini()
        else:
            self._load_from_env()
    
    def _load_from_ini(self):
        """Load configuration from config.ini file"""
        print("📄 Loading configuration from config.ini")
        parser = configparser.ConfigParser()
        parser.read('config.ini')
        
        # Flask
        self.SECRET_KEY = parser.get('FLASK', 'SECRET_KEY', fallback='dev-secret-key')
        self.FLASK_ENV = parser.get('FLASK', 'ENV', fallback='production')
        self.FLASK_DEBUG = self.FLASK_ENV == 'development'
        self.SESSION_LIFETIME = 86400
        
        # MySQL
        self.MYSQL_HOST = parser.get('MYSQL', 'HOST', fallback='localhost')
        self.MYSQL_PORT = int(parser.get('MYSQL', 'PORT', fallback='3306'))
        self.MYSQL_USER = parser.get('MYSQL', 'USER', fallback='root')
        self.MYSQL_PASSWORD = parser.get('MYSQL', 'PASSWORD', fallback='')
        self.MYSQL_DATABASE = parser.get('MYSQL', 'DATABASE', fallback='tenantguard_db')
        
        # OpenAI (from OPENROUTER section for compatibility)
        self.OPENAI_API_KEY = parser.get('OPENROUTER', 'API_KEY', fallback='')
        self.OPENAI_BASE_URL = parser.get('OPENROUTER', 'BASE_URL', fallback='https://api.openai.com/v1')
        self.OPENAI_MODEL = parser.get('OPENROUTER', 'DEFAULT_MODEL', fallback='gpt-4o-mini')
        self.OPENAI_EMBEDDING_MODEL = parser.get('OPENROUTER', 'EMBEDDING_MODEL', fallback='text-embedding-3-small')
        
        # Pinecone
        self.PINECONE_API_KEY = parser.get('PINECONE', 'API_KEY', fallback='')
        self.PINECONE_INDEX_NAME = parser.get('PINECONE', 'INDEX_NAME', fallback='default')
        self.PINECONE_ENVIRONMENT = parser.get('PINECONE', 'ENVIRONMENT', fallback='us-east-1')
        
        # App Settings
        self.MAX_CHAT_HISTORY = int(parser.get('APP_SETTINGS', 'MAX_CHAT_HISTORY', fallback='20'))
        self.EMBEDDING_DIMENSION = int(parser.get('APP_SETTINGS', 'EMBEDDING_DIMENSION', fallback='1536'))
        self.TOP_K_RESULTS = int(parser.get('APP_SETTINGS', 'TOP_K_RESULTS', fallback='5'))
        self.CHUNK_SIZE = int(parser.get('APP_SETTINGS', 'CHUNK_SIZE', fallback='500'))
        self.CHUNK_OVERLAP = int(parser.get('APP_SETTINGS', 'CHUNK_OVERLAP', fallback='50'))
        
        # Additional settings
        self.APP_PORT = 5000
        self.APP_HOST = '0.0.0.0'
        self.SIMILARITY_THRESHOLD = 0.7
        self.MAX_CONTENT_LENGTH = 10 * 1024 * 1024
        
        # SMTP
        self.SMTP_SERVER = 'smtp.gmail.com'
        self.SMTP_PORT = 587
        self.SMTP_USERNAME = ''
        self.SMTP_PASSWORD = ''
        self.SMTP_FROM_EMAIL = 'noreply@tenantguard.com'
    
    def _load_from_env(self):
        """Load configuration from environment variables"""
        print("🌍 Loading configuration from environment variables")
        
        # Flask
        self.SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
        self.FLASK_ENV = os.getenv('FLASK_ENV', 'production')
        self.FLASK_DEBUG = os.getenv('FLASK_DEBUG', '0') == '1'
        self.SESSION_LIFETIME = int(os.getenv('SESSION_LIFETIME', '86400'))
        
        # MySQL
        self.MYSQL_HOST = os.getenv('MYSQL_HOST', 'localhost')
        self.MYSQL_PORT = int(os.getenv('MYSQL_PORT', '3306'))
        self.MYSQL_USER = os.getenv('MYSQL_USER', 'root')
        self.MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', '')
        self.MYSQL_DATABASE = os.getenv('MYSQL_DATABASE', 'tenantguard_db')
        
        # OpenAI
        self.OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
        self.OPENAI_BASE_URL = os.getenv('OPENAI_BASE_URL', 'https://api.openai.com/v1')
        self.OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4o-mini')
        self.OPENAI_EMBEDDING_MODEL = os.getenv('OPENAI_EMBEDDING_MODEL', 'text-embedding-3-small')
        
        # Pinecone
        self.PINECONE_API_KEY = os.getenv('PINECONE_API_KEY', '')
        self.PINECONE_INDEX_NAME = os.getenv('PINECONE_INDEX_NAME', 'default')
        self.PINECONE_ENVIRONMENT = os.getenv('PINECONE_ENVIRONMENT', 'us-east-1')
        
        # App Settings
        self.MAX_CHAT_HISTORY = int(os.getenv('MAX_CHAT_HISTORY', '20'))
        self.EMBEDDING_DIMENSION = int(os.getenv('EMBEDDING_DIMENSION', '1536'))
        self.TOP_K_RESULTS = int(os.getenv('TOP_K_RESULTS', '5'))
        self.CHUNK_SIZE = int(os.getenv('CHUNK_SIZE', '500'))
        self.CHUNK_OVERLAP = int(os.getenv('CHUNK_OVERLAP', '50'))
        self.SIMILARITY_THRESHOLD = float(os.getenv('SIMILARITY_THRESHOLD', '0.7'))
        
        # Application
        self.APP_PORT = int(os.getenv('APP_PORT', '5000'))
        self.APP_HOST = os.getenv('APP_HOST', '0.0.0.0')
        self.MAX_CONTENT_LENGTH = int(os.getenv('MAX_CONTENT_LENGTH', '10485760'))
        
        # SMTP
        self.SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.SMTP_PORT = int(os.getenv('SMTP_PORT', '587'))
        self.SMTP_USERNAME = os.getenv('SMTP_USERNAME', '')
        self.SMTP_PASSWORD = os.getenv('SMTP_PASSWORD', '')
        self.SMTP_FROM_EMAIL = os.getenv('SMTP_FROM_EMAIL', 'noreply@tenantguard.com')
    
    def validate(self):
        """Validate critical configuration"""
        issues = []
        
        if not self.OPENAI_API_KEY:
            issues.append("OPENAI_API_KEY is not set")
        
        if not self.PINECONE_API_KEY:
            issues.append("PINECONE_API_KEY is not set")
        
        if not self.MYSQL_PASSWORD:
            issues.append("MYSQL_PASSWORD is not set")
        
        if self.SECRET_KEY in ['dev-secret-key', 'dev-secret-key-change-in-production'] and self.FLASK_ENV == 'production':
            issues.append("SECRET_KEY should be changed in production")
        
        return issues
    
    def print_config(self, hide_secrets=True):
        """Print current configuration (for debugging)"""
        def mask(value, show_chars=4):
            if not value or not hide_secrets:
                return value
            if len(value) <= show_chars:
                return '*' * len(value)
            return value[:show_chars] + '*' * (len(value) - show_chars)
# Create singleton config instance
config = Config()

# Validate on import (only show warnings, don't stop)
validation_issues = config.validate()
if validation_issues:
    for issue in validation_issues:
        print(f"   • {issue}")
    print()