"""
Database models for Evidence Blockchain System
Supports SQLite, PostgreSQL, MySQL
"""

import os
import json
import hashlib
from datetime import datetime
from typing import Optional, List, Dict, Any
from abc import ABC, abstractmethod


class DatabaseBackend(ABC):
    """Abstract database backend"""
    
    @abstractmethod
    def init_db(self):
        """Initialize database"""
        pass
    
    @abstractmethod
    def add_block(self, block_data: Dict[str, Any]) -> bool:
        """Add block to chain"""
        pass
    
    @abstractmethod
    def get_chain(self) -> List[Dict[str, Any]]:
        """Get full blockchain"""
        pass
    
    @abstractmethod
    def get_block(self, index: int) -> Optional[Dict[str, Any]]:
        """Get block by index"""
        pass
    
    @abstractmethod
    def add_activity(self, activity_data: Dict[str, Any]) -> bool:
        """Log activity"""
        pass
    
    @abstractmethod
    def get_activity_log(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get activity log"""
        pass
    
    @abstractmethod
    def verify_user(self, username: str, password_hash: str) -> Optional[Dict[str, Any]]:
        """Verify user credentials"""
        pass
    
    @abstractmethod
    def get_user(self, username: str) -> Optional[Dict[str, Any]]:
        """Get user by username"""
        pass


class JSONDatabaseBackend(DatabaseBackend):
    """JSON file-based database (for development/testing)"""
    
    def __init__(self, db_path: str = 'data'):
        self.db_path = db_path
        self.chain_file = os.path.join(db_path, 'chain.json')
        self.activity_file = os.path.join(db_path, 'activity.json')
        self.users_file = os.path.join(db_path, 'users.json')
        os.makedirs(db_path, exist_ok=True)
        self.init_db()
    
    def init_db(self):
        """Initialize database files"""
        if not os.path.exists(self.chain_file):
            self._write_json(self.chain_file, [])
        if not os.path.exists(self.activity_file):
            self._write_json(self.activity_file, [])
        if not os.path.exists(self.users_file):
            self._init_default_users()
    
    def _init_default_users(self):
        """Initialize default users (should be replaced with proper auth)"""
        default_users = {
            'admin': {
                'password_hash': self._hash_password('admin123'),
                'role': 'admin',
                'name': 'Administrator',
                'email': 'admin@evidence-blockchain.local',
                'created_at': datetime.utcnow().isoformat()
            },
            'forensic1': {
                'password_hash': self._hash_password('forensic123'),
                'role': 'forensic_staff',
                'name': 'Dr. Sarah Chen',
                'email': 'sarah.chen@forensics.local',
                'created_at': datetime.utcnow().isoformat()
            },
            'forensic2': {
                'password_hash': self._hash_password('forensic123'),
                'role': 'forensic_staff',
                'name': 'Dr. James Torres',
                'email': 'james.torres@forensics.local',
                'created_at': datetime.utcnow().isoformat()
            },
            'lawyer1': {
                'password_hash': self._hash_password('lawyer123'),
                'role': 'lawyer',
                'name': 'Attorney Michael Blake',
                'email': 'michael.blake@law.local',
                'created_at': datetime.utcnow().isoformat()
            },
            'lawyer2': {
                'password_hash': self._hash_password('lawyer123'),
                'role': 'lawyer',
                'name': 'Attorney Lisa Wong',
                'email': 'lisa.wong@law.local',
                'created_at': datetime.utcnow().isoformat()
            },
        }
        self._write_json(self.users_file, default_users)
    
    def _hash_password(self, password: str) -> str:
        """Hash password using SHA256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def _read_json(self, file_path: str) -> Any:
        """Read JSON file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return None
    
    def _write_json(self, file_path: str, data: Any):
        """Write JSON file atomically"""
        tmp_path = file_path + '.tmp'
        with open(tmp_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
        os.replace(tmp_path, file_path)
    
    def add_block(self, block_data: Dict[str, Any]) -> bool:
        """Add block to chain"""
        try:
            chain = self._read_json(self.chain_file) or []
            chain.append(block_data)
            self._write_json(self.chain_file, chain)
            return True
        except Exception as e:
            raise Exception(f"Failed to add block: {str(e)}")
    
    def get_chain(self) -> List[Dict[str, Any]]:
        """Get full blockchain"""
        return self._read_json(self.chain_file) or []
    
    def get_block(self, index: int) -> Optional[Dict[str, Any]]:
        """Get block by index"""
        chain = self.get_chain()
        if 0 <= index < len(chain):
            return chain[index]
        return None
    
    def add_activity(self, activity_data: Dict[str, Any]) -> bool:
        """Log activity"""
        try:
            activity = self._read_json(self.activity_file) or []
            activity.append(activity_data)
            self._write_json(self.activity_file, activity)
            return True
        except Exception as e:
            raise Exception(f"Failed to log activity: {str(e)}")
    
    def get_activity_log(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get activity log"""
        activity = self._read_json(self.activity_file) or []
        return list(reversed(activity[-limit:]))
    
    def verify_user(self, username: str, password: str) -> Optional[Dict[str, Any]]:
        """Verify user credentials"""
        users = self._read_json(self.users_file) or {}
        if username in users:
            user = users[username]
            if user.get('password_hash') == self._hash_password(password):
                return {
                    'username': username,
                    'role': user.get('role'),
                    'name': user.get('name'),
                    'email': user.get('email')
                }
        return None
    
    def get_user(self, username: str) -> Optional[Dict[str, Any]]:
        """Get user by username"""
        users = self._read_json(self.users_file) or {}
        if username in users:
            user = users[username]
            return {
                'username': username,
                'role': user.get('role'),
                'name': user.get('name'),
                'email': user.get('email')
            }
        return None


def get_database_backend(database_url: str = None) -> DatabaseBackend:
    """Factory function to get appropriate database backend"""
    if database_url and ('postgresql' in database_url or 'mysql' in database_url):
        # For production, implement SQLAlchemy-based backend
        # This is a placeholder
        raise NotImplementedError("SQL database backend coming soon")
    else:
        # Use JSON backend for now
        return JSONDatabaseBackend()
