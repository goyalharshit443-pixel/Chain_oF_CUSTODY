#!/usr/bin/env python3
"""
Validation Script - Verify Evidence Blockchain System Setup
Run this to check if everything is configured correctly
"""

import os
import sys
import json
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

def print_header(text):
    """Print formatted header"""
    print(f"\n{'='*60}")
    print(f"  {text}")
    print(f"{'='*60}")

def print_check(name, passed, details=""):
    """Print check result"""
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"  {status} - {name}")
    if details:
        print(f"         {details}")

def check_python_version():
    """Check Python version"""
    print_header("1. Python Version")
    version = sys.version_info
    required = (3, 8)
    passed = version >= required
    print_check("Python 3.8+", passed, f"Current: {version.major}.{version.minor}.{version.micro}")
    return passed

def check_imports():
    """Check if required packages can be imported"""
    print_header("2. Required Packages")
    
    packages = {
        'flask': 'Flask Web Framework',
        'dotenv': 'Environment Variables',
        'config': 'Configuration Module',
        'database': 'Database Module',
        'storage': 'Storage Module',
        'blockchain': 'Blockchain Module',
        'auth': 'Authentication Module',
    }
    
    all_passed = True
    for module, description in packages.items():
        try:
            __import__(module)
            print_check(description, True, f"Import: {module}")
        except ImportError as e:
            print_check(description, False, f"Import failed: {module}")
            all_passed = False
    
    return all_passed

def check_optional_packages():
    """Check optional cloud storage packages"""
    print_header("3. Optional Cloud Storage Packages")
    
    optional = {
        'boto3': 'AWS S3 Support',
        'azure.storage.blob': 'Azure Blob Support',
    }
    
    for package, description in optional.items():
        try:
            __import__(package)
            print_check(description, True, f"Available: {package}")
        except ImportError:
            print_check(description, False, f"Not installed: {package} (optional)")
    
    return True

def check_file_structure():
    """Check if required files exist"""
    print_header("4. File Structure")
    
    required_files = {
        'app.py': 'Main Flask Application',
        'config.py': 'Configuration Module',
        'database.py': 'Database Module',
        'storage.py': 'Storage Module',
        'blockchain.py': 'Blockchain Module',
        'auth.py': 'Authentication Module',
        'requirements.txt': 'Dependencies',
        '.env.example': 'Environment Template',
        'README.md': 'Documentation',
    }
    
    all_passed = True
    for filename, description in required_files.items():
        exists = os.path.exists(filename)
        print_check(description, exists, f"File: {filename}")
        if not exists:
            all_passed = False
    
    return all_passed

def check_env_configuration():
    """Check .env configuration"""
    print_header("5. Environment Configuration")
    
    env_file = '.env'
    if load_dotenv is None:
        raise ImportError("python-dotenv not installed")
    if os.path.exists(env_file):
        print_check(".env file exists", True)
        
        try:
            load_dotenv()
            
            flask_env = os.getenv('FLASK_ENV', 'not set')
            secret_key = os.getenv('SECRET_KEY', 'not set')
            db_url = os.getenv('DATABASE_URL', 'not set')
            storage_type = os.getenv('STORAGE_TYPE', 'not set')
            
            print_check("FLASK_ENV", flask_env != 'not set', f"Value: {flask_env}")
            print_check("SECRET_KEY", secret_key != 'not set', 
                       f"Value: {'***' if secret_key != 'not set' else 'not set'}")
            print_check("DATABASE_URL", db_url != 'not set',
                       f"Value: {db_url[:50]}..." if len(db_url) > 50 else f"Value: {db_url}")
            print_check("STORAGE_TYPE", storage_type != 'not set',
                       f"Value: {storage_type}")
            
            return True
        except Exception as e:
            print_check(".env parsing", False, str(e))
            return False
    else:
        print_check(".env file exists", False, 
                   "Copy .env.example to .env and configure")
        return False

def check_database():
    """Check database connectivity"""
    print_header("6. Database Configuration")
    
    try:
        from database import get_database_backend
        db = get_database_backend()
        
        print_check("Database Backend", True, "Successfully initialized")
        
        chain = db.get_chain()
        print_check("Blockchain Loaded", True, f"Blocks in chain: {len(chain)}")
        
        # Check for genesis block
        if len(chain) > 0 and chain[0]['evidence_hash'] == '0':
            print_check("Genesis Block", True, "Found")
        else:
            print_check("Genesis Block", False, "Missing")
        
        return True
    except Exception as e:
        print_check("Database Setup", False, str(e))
        return False

def check_storage():
    """Check storage backend"""
    print_header("7. Storage Configuration")
    
    try:
        from config import get_config
        from storage import get_storage_backend
        
        config = get_config()
        storage = get_storage_backend(config)
        
        storage_type = config.STORAGE_TYPE
        print_check(f"Storage Backend ({storage_type})", True, 
                   f"Storage type: {storage_type}")
        
        if storage_type == 'local':
            storage_path = config.LOCAL_STORAGE_PATH
            print_check("Local Storage Path", True, f"Path: {storage_path}")
        elif storage_type == 's3':
            print_check("AWS S3 Configuration", True,
                       f"Bucket: {config.AWS_S3_BUCKET}")
        elif storage_type == 'azure':
            print_check("Azure Blob Configuration", True,
                       f"Container: {config.AZURE_CONTAINER_NAME}")
        
        return True
    except Exception as e:
        print_check("Storage Setup", False, str(e))
        return False

def check_blockchain():
    """Check blockchain functionality"""
    print_header("8. Blockchain Functionality")
    
    try:
        from database import get_database_backend
        from storage import get_storage_backend
        from config import get_config
        from blockchain import Blockchain, sha256_of_bytes
        
        config = get_config()
        db = get_database_backend()
        storage = get_storage_backend(config)
        bc = Blockchain(db_backend=db, storage_backend=storage)
        
        print_check("Blockchain Initialized", True)
        
        # Verify chain
        is_valid, message = bc.verify_chain()
        print_check("Chain Verification", is_valid, f"Status: {message}")
        
        # Test hash function
        test_hash = sha256_of_bytes(b"test data")
        is_valid_hash = len(test_hash) == 64  # SHA-256 is 64 hex characters
        print_check("Hash Function", is_valid_hash, f"Hash length: {len(test_hash)}")
        
        return True
    except Exception as e:
        print_check("Blockchain Setup", False, str(e))
        return False

def check_security():
    """Check security configuration"""
    print_header("9. Security Configuration")
    
    from config import get_config
    config = get_config()
    
    print_check("Flask Debugging", not config.DEBUG, 
               f"DEBUG={config.DEBUG} (should be False in production)")
    print_check("Session Cookie Security", config.SESSION_COOKIE_SECURE,
               f"SECURE={config.SESSION_COOKIE_SECURE}")
    print_check("Session Cookie HTTPOnly", config.SESSION_COOKIE_HTTPONLY,
               f"HTTPONLY={config.SESSION_COOKIE_HTTPONLY}")
    print_check("Session Cookie SameSite", config.SESSION_COOKIE_SAMESITE == 'Strict',
               f"SAMESITE={config.SESSION_COOKIE_SAMESITE}")
    
    return True

def check_logs():
    """Check logs directory"""
    print_header("10. Logging Configuration")
    
    logs_dir = Path('logs')
    if not logs_dir.exists():
        logs_dir.mkdir(exist_ok=True)
        print_check("Logs Directory", True, "Created logs directory")
    else:
        print_check("Logs Directory", True, f"Path: {logs_dir.absolute()}")
    
    return True

def run_all_checks():
    """Run all checks"""
    print("\n" + "="*60)
    print("  EVIDENCE BLOCKCHAIN SYSTEM - VALIDATION")
    print("="*60)
    
    checks = [
        ("Python Version", check_python_version),
        ("Required Packages", check_imports),
        ("Optional Packages", check_optional_packages),
        ("File Structure", check_file_structure),
        ("Environment Config", check_env_configuration),
        ("Database Setup", check_database),
        ("Storage Setup", check_storage),
        ("Blockchain", check_blockchain),
        ("Security", check_security),
        ("Logs Directory", check_logs),
    ]
    
    results = {}
    for name, check_func in checks:
        try:
            results[name] = check_func()
        except Exception as e:
            print(f"\n❌ ERROR in {name}: {str(e)}")
            results[name] = False
    
    # Summary
    print_header("VALIDATION SUMMARY")
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for name, result in results.items():
        status = "✅" if result else "❌"
        print(f"  {status} {name}")
    
    print(f"\nResult: {passed}/{total} checks passed")
    
    if passed == total:
        print("\n✅ SYSTEM IS PROPERLY CONFIGURED!")
        print("\nNext steps:")
        print("  1. Run: python app.py")
        print("  2. Open: http://localhost:5000")
        print("  3. Login with: admin / admin123")
    else:
        print("\n❌ SOME CHECKS FAILED")
        print("\nPlease fix the issues above and try again:")
        print("  1. Review .env.example for configuration")
        print("  2. Copy: cp .env.example .env")
        print("  3. Edit: nano .env (or your editor)")
        print("  4. Rerun: python validate.py")
    
    print("\n" + "="*60 + "\n")
    
    return passed == total

if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    success = run_all_checks()
    sys.exit(0 if success else 1)
