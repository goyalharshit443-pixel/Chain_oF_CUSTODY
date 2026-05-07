"""
Professional Blockchain Implementation with Database and Storage Abstraction
"""

import os
import json
import hashlib
import logging
from datetime import datetime
from typing import Tuple, Dict, Optional, List
from database import DatabaseBackend, JSONDatabaseBackend
from storage import StorageBackend, LocalStorageBackend


logger = logging.getLogger(__name__)


def sha256_of_bytes(b: bytes) -> str:
    """Compute SHA256 hash of bytes"""
    return hashlib.sha256(b).hexdigest()


def sha256_of_file(path: str) -> str:
    """Compute SHA256 hash of a file"""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            h.update(chunk)
    return h.hexdigest()


class Block:
    """Immutable block in the blockchain"""
    
    def __init__(self, index: int, timestamp: str, evidence_hash: str, 
                 metadata: Dict, prev_hash: str):
        self.index = index
        self.timestamp = timestamp
        self.evidence_hash = evidence_hash
        self.metadata = metadata
        self.prev_hash = prev_hash
        self.hash = self.compute_hash()

    def compute_hash(self) -> str:
        """Compute cryptographic hash of block"""
        payload = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "evidence_hash": self.evidence_hash,
            "metadata": self.metadata,
            "prev_hash": self.prev_hash,
        }, sort_keys=True)
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def to_dict(self) -> Dict:
        """Convert block to dictionary"""
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "evidence_hash": self.evidence_hash,
            "metadata": self.metadata,
            "prev_hash": self.prev_hash,
            "hash": self.hash,
        }


class Blockchain:
    """Professional Blockchain for Evidence Management"""
    
    def __init__(self, db_backend: DatabaseBackend = None, 
                 storage_backend: StorageBackend = None):
        """Initialize blockchain with database and storage backends"""
        self.db = db_backend or JSONDatabaseBackend()
        self.storage = storage_backend or LocalStorageBackend('data/evidence_files')
        
        # Initialize database and create genesis block if needed
        self.db.init_db()
        if len(self.db.get_chain()) == 0:
            self.create_genesis()
        
        logger.info(f"Blockchain initialized with {len(self.db.get_chain())} blocks")

    def create_genesis(self) -> None:
        """Create genesis (first) block"""
        genesis = Block(
            index=0,
            timestamp=datetime.utcnow().isoformat(),
            evidence_hash="0",
            metadata={"note": "genesis block", "version": "1.0"},
            prev_hash="0"
        )
        self.db.add_block(genesis.to_dict())
        logger.info("Genesis block created")

    def log_activity(self, user: str, role: str, action: str, details: str = "") -> None:
        """Log user activity for audit trail"""
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "user": user,
            "role": role,
            "action": action,
            "details": details
        }
        self.db.add_activity(log_entry)
        logger.info(f"Activity logged: {user} - {action}")

    def last_block(self) -> Dict:
        """Get the last block in the chain"""
        chain = self.db.get_chain()
        return chain[-1] if chain else None

    def add_evidence(self, src_path: str, metadata: Dict) -> Tuple[Dict, str]:
        """Add evidence to blockchain and store file"""
        try:
            # Compute file hash
            evidence_hash = sha256_of_file(src_path)
            filename = os.path.basename(src_path)
            remote_path = f"evidence/{evidence_hash}_{filename}"
            
            # Upload to storage backend
            storage_path = self.storage.upload_file(src_path, remote_path)
            logger.info(f"Evidence uploaded: {remote_path}")
            
            # Create and add block
            chain = self.db.get_chain()
            index = len(chain)
            timestamp = datetime.utcnow().isoformat()
            prev_hash = self.last_block()["hash"]
            
            # Add metadata
            metadata['storage_path'] = remote_path
            metadata['uploaded_at'] = timestamp
            
            block = Block(index, timestamp, evidence_hash, metadata, prev_hash)
            self.db.add_block(block.to_dict())
            
            logger.info(f"Block added at index {index} for case {metadata.get('case_id')}")
            return block.to_dict(), storage_path
        except Exception as e:
            logger.error(f"Failed to add evidence: {str(e)}")
            raise

    def verify_chain(self) -> Tuple[bool, str]:
        """Verify blockchain integrity"""
        try:
            chain = self.db.get_chain()
            for i, blk in enumerate(chain):
                if i == 0:
                    continue
                expected_prev = chain[i - 1]["hash"]
                if blk["prev_hash"] != expected_prev:
                    msg = f"Broken prev_hash at index {i}"
                    logger.warning(f"Chain verification failed: {msg}")
                    return False, msg
                
                # Recompute hash
                payload = json.dumps({
                    "index": blk["index"],
                    "timestamp": blk["timestamp"],
                    "evidence_hash": blk["evidence_hash"],
                    "metadata": blk["metadata"],
                    "prev_hash": blk["prev_hash"],
                }, sort_keys=True)
                actual = hashlib.sha256(payload.encode("utf-8")).hexdigest()
                if actual != blk["hash"]:
                    msg = f"Hash mismatch at index {i}"
                    logger.warning(f"Chain verification failed: {msg}")
                    return False, msg
            
            logger.info("Chain verification successful")
            return True, "Chain integrity verified"
        except Exception as e:
            logger.error(f"Chain verification error: {str(e)}")
            return False, f"Verification error: {str(e)}"

    def get_chain(self) -> List[Dict]:
        """Get full blockchain"""
        return self.db.get_chain()

    def get_block(self, index: int) -> Optional[Dict]:
        """Get block by index"""
        return self.db.get_block(index)

    def find_by_case(self, case_id: str) -> List[Dict]:
        """Find all blocks for a case"""
        chain = self.db.get_chain()
        return [b for b in chain if b.get("metadata", {}).get("case_id") == case_id]

    def get_activity_log(self, limit: int = 100) -> List[Dict]:
        """Get activity log"""
        return self.db.get_activity_log(limit)

    def get_activity_by_case(self, case_id: str) -> List[Dict]:
        """Get activity for specific case"""
        activity = self.db.get_activity_log(1000)
        return [a for a in activity if case_id in a.get("details", "")]

    def get_user_activity(self, user: str, limit: int = 50) -> List[Dict]:
        """Get activity for specific user"""
        activity = self.db.get_activity_log(limit * 2)
        return [a for a in activity if a["user"] == user][:limit]
