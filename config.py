"""
Configuration management for Evidence Blockchain System
Supports multiple deployment environments with environment variables
"""

import os
from datetime import timedelta

class Config:
    """Base configuration"""
    # Flask
    SECRET_KEY = os.getenv('SECRET_KEY', 'change-me-in-production')
    DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
    
    # Session
    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)
    SESSION_COOKIE_SECURE = os.getenv('SESSION_COOKIE_SECURE', 'True').lower() == 'true'
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Strict'
    
    # Database
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///blockchain.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Storage
    STORAGE_TYPE = os.getenv('STORAGE_TYPE', 'local')  # 'local', 's3', 'azure'
    LOCAL_STORAGE_PATH = os.getenv('LOCAL_STORAGE_PATH', 'data/evidence_files')
    
    # AWS S3
    AWS_S3_BUCKET = os.getenv('AWS_S3_BUCKET', '')
    AWS_S3_REGION = os.getenv('AWS_S3_REGION', 'us-east-1')
    AWS_ACCESS_KEY_ID = os.getenv('AWS_ACCESS_KEY_ID', '')
    AWS_SECRET_ACCESS_KEY = os.getenv('AWS_SECRET_ACCESS_KEY', '')
    
    # Azure Blob Storage
    AZURE_STORAGE_CONNECTION_STRING = os.getenv('AZURE_STORAGE_CONNECTION_STRING', '')
    AZURE_CONTAINER_NAME = os.getenv('AZURE_CONTAINER_NAME', 'evidence-files')
    
    # Security
    MAX_CONTENT_LENGTH = 500 * 1024 * 1024  # 500MB max file size
    ALLOWED_EXTENSIONS = {'txt', 'pdf', 'doc', 'docx', 'jpg', 'jpeg', 'png', 'gif', 'zip', 'log'}
    
    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', 'logs/blockchain.log')


class DevelopmentConfig(Config):
    """Development environment"""
    DEBUG = True
    DATABASE_URL = 'sqlite:///blockchain_dev.db'
    SESSION_COOKIE_SECURE = False
    STORAGE_TYPE = 'local'


class ProductionConfig(Config):
    """Production environment"""
    DEBUG = False
    SESSION_COOKIE_SECURE = True
    # Must set DATABASE_URL, SECRET_KEY in environment variables
    STORAGE_TYPE = os.getenv('STORAGE_TYPE', 's3')


class TestingConfig(Config):
    """Testing environment"""
    TESTING = True
    DATABASE_URL = 'sqlite:///:memory:'
    STORAGE_TYPE = 'local'


def get_config():
    """Get configuration based on environment"""
    env = os.getenv('FLASK_ENV', 'development').lower()
    configs = {
        'development': DevelopmentConfig,
        'production': ProductionConfig,
        'testing': TestingConfig,
    }
    return configs.get(env, DevelopmentConfig)
