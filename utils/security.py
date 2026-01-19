"""
Security Module
Handle encryption, API key security, dan rate limiting
"""

from cryptography.fernet import Fernet
import os
import time
from typing import Tuple, Optional, Dict
import hashlib
import secrets
from config.settings import settings

class SecurityManager:
    """
    Manage API key encryption dan decryption
    Supaya API keys tidak tersimpan plain text
    """
    
    def __init__(self):
        """Initialize security manager dengan encryption key"""
        # Load encryption key dari environment
        key = settings.ENCRYPTION_KEY
        
        if not key:
            # Generate new key jika belum ada
            key = Fernet.generate_key().decode()
            print("⚠️ WARNING: Generated new encryption key!")
            print(f"   Add this to your .env file:")
            print(f"   ENCRYPTION_KEY={key}")
            print()
        
        # Convert to bytes jika masih string
        if isinstance(key, str):
            key = key.encode()
        
        self.cipher = Fernet(key)
    
    def encrypt_api_key(self, api_key: str) -> str:
        """
        Encrypt API key untuk storage
        
        Args:
            api_key: Plain text API key
            
        Returns:
            Encrypted API key (base64 string)
            
        Example:
            >>> security = SecurityManager()
            >>> encrypted = security.encrypt_api_key("AIzaSy...")
            >>> print(encrypted)  # "gAAAAB..."
        """
        try:
            encrypted_bytes = self.cipher.encrypt(api_key.encode())
            return encrypted_bytes.decode()
        except Exception as e:
            raise ValueError(f"Failed to encrypt API key: {str(e)}")
    
    def decrypt_api_key(self, encrypted_key: str) -> str:
        """
        Decrypt API key dari storage
        
        Args:
            encrypted_key: Encrypted API key (base64 string)
            
        Returns:
            Plain text API key
            
        Example:
            >>> decrypted = security.decrypt_api_key("gAAAAB...")
            >>> print(decrypted)  # "AIzaSy..."
        """
        try:
            decrypted_bytes = self.cipher.decrypt(encrypted_key.encode())
            return decrypted_bytes.decode()
        except Exception as e:
            raise ValueError(f"Failed to decrypt API key: {str(e)}")
    
    @staticmethod
    def hash_string(text: str) -> str:
        """
        Create hash dari string (untuk session IDs, cache keys, etc)
        
        Args:
            text: Text yang akan di-hash
            
        Returns:
            SHA256 hash string
            
        Example:
            >>> hash_val = SecurityManager.hash_string("user_123")
            >>> print(hash_val)  # "a665a45..."
        """
        return hashlib.sha256(text.encode()).hexdigest()
    
    @staticmethod
    def generate_token(length: int = 32) -> str:
        """
        Generate random secure token
        
        Args:
            length: Panjang token
            
        Returns:
            Random hex token
            
        Example:
            >>> token = SecurityManager.generate_token()
            >>> print(token)  # "f3a7b2..."
        """
        return secrets.token_hex(length)


class UserRateLimiter:
    """
    Rate limiter per user/session
    Mencegah abuse API calls
    """
    
    def __init__(self):
        """Initialize rate limiter"""
        # Structure: {session_id: [(timestamp, count), ...]}
        self.requests: Dict[str, list] = {}
        
        # Limits dari config
        self.max_per_minute = settings.RATE_LIMIT_CALLS_PER_MINUTE
        self.max_per_hour = settings.RATE_LIMIT_CALLS_PER_HOUR
    
    def check_limit(self, session_id: str) -> Tuple[bool, Optional[str]]:
        """
        Check apakah user sudah exceed rate limit
        
        Args:
            session_id: Unique identifier untuk user/session
            
        Returns:
            (allowed, error_message) - (True, None) jika allowed
            
        Example:
            >>> limiter = UserRateLimiter()
            >>> allowed, error = limiter.check_limit("session_123")
            >>> if not allowed:
            >>>     print(error)  # "Rate limit exceeded..."
        """
        current_time = time.time()
        
        # Initialize jika belum ada
        if session_id not in self.requests:
            self.requests[session_id] = []
        
        # Clean old requests (older than 1 hour)
        self.requests[session_id] = [
            (timestamp, count) 
            for timestamp, count in self.requests[session_id]
            if current_time - timestamp < 3600
        ]
        
        # Check minute limit
        recent_minute = [
            count 
            for timestamp, count in self.requests[session_id]
            if current_time - timestamp < 60
        ]
        
        minute_count = sum(recent_minute)
        if minute_count >= self.max_per_minute:
            wait_time = 60 - (current_time - self.requests[session_id][-1][0])
            return False, f"⏸️ Rate limit: max {self.max_per_minute} requests/minute. Wait {int(wait_time)}s"
        
        # Check hour limit
        hour_count = sum(count for _, count in self.requests[session_id])
        if hour_count >= self.max_per_hour:
            # Find oldest request in last hour
            oldest = min(ts for ts, _ in self.requests[session_id])
            wait_time = 3600 - (current_time - oldest)
            return False, f"⏸️ Rate limit: max {self.max_per_hour} requests/hour. Wait {int(wait_time/60)}m"
        
        # Add current request
        self.requests[session_id].append((current_time, 1))
        
        return True, None
    
    def get_remaining_calls(self, session_id: str) -> Dict[str, int]:
        """
        Get berapa banyak calls yang tersisa
        
        Args:
            session_id: User session ID
            
        Returns:
            Dictionary dengan remaining calls per minute dan per hour
            
        Example:
            >>> remaining = limiter.get_remaining_calls("session_123")
            >>> print(remaining)  # {"per_minute": 25, "per_hour": 450}
        """
        if session_id not in self.requests:
            return {
                "per_minute": self.max_per_minute,
                "per_hour": self.max_per_hour
            }
        
        current_time = time.time()
        
        # Count recent requests
        minute_count = sum(
            count for timestamp, count in self.requests[session_id]
            if current_time - timestamp < 60
        )
        
        hour_count = sum(
            count for timestamp, count in self.requests[session_id]
            if current_time - timestamp < 3600
        )
        
        return {
            "per_minute": max(0, self.max_per_minute - minute_count),
            "per_hour": max(0, self.max_per_hour - hour_count)
        }
    
    def reset_user(self, session_id: str):
        """
        Reset rate limit untuk user tertentu
        (Useful untuk testing atau admin override)
        
        Args:
            session_id: User session ID
        """
        if session_id in self.requests:
            del self.requests[session_id]
    
    def cleanup_old_sessions(self, max_age_hours: int = 24):
        """
        Cleanup session lama dari memory
        
        Args:
            max_age_hours: Maximum age dalam hours
        """
        current_time = time.time()
        max_age_seconds = max_age_hours * 3600
        
        sessions_to_remove = []
        
        for session_id, requests in self.requests.items():
            if not requests:
                sessions_to_remove.append(session_id)
                continue
            
            # Check oldest request
            oldest_request = min(ts for ts, _ in requests)
            if current_time - oldest_request > max_age_seconds:
                sessions_to_remove.append(session_id)
        
        for session_id in sessions_to_remove:
            del self.requests[session_id]
        
        return len(sessions_to_remove)


# Global instances
security_manager = SecurityManager()
rate_limiter = UserRateLimiter()


# === USAGE EXAMPLES ===
if __name__ == "__main__":
    """
    Test/Demo untuk security module
    Run: python utils/security.py
    """
    
    print("🔒 Testing Security Module...\n")
    
    # Test 1: Encryption/Decryption
    print("1️⃣ Testing API Key Encryption:")
    test_api_key = "AIzaSyAbc123_TestKey_xyz789"
    
    # Encrypt
    encrypted = security_manager.encrypt_api_key(test_api_key)
    print(f"  Original: {test_api_key}")
    print(f"  Encrypted: {encrypted[:50]}...")
    
    # Decrypt
    decrypted = security_manager.decrypt_api_key(encrypted)
    print(f"  Decrypted: {decrypted}")
    print(f"  Match: {'✅ YES' if decrypted == test_api_key else '❌ NO'}")
    
    # Test 2: Hashing
    print("\n2️⃣ Testing String Hashing:")
    test_string = "user_session_123"
    hash_val = security_manager.hash_string(test_string)
    print(f"  String: {test_string}")
    print(f"  Hash: {hash_val}")
    
    # Test 3: Token Generation
    print("\n3️⃣ Testing Token Generation:")
    token1 = security_manager.generate_token(16)
    token2 = security_manager.generate_token(16)
    print(f"  Token 1: {token1}")
    print(f"  Token 2: {token2}")
    print(f"  Unique: {'✅ YES' if token1 != token2 else '❌ NO'}")
    
    # Test 4: Rate Limiting
    print("\n4️⃣ Testing Rate Limiter:")
    session_id = "test_session_123"
    
    # Simulate multiple requests
    for i in range(5):
        allowed, error = rate_limiter.check_limit(session_id)
        status = "✅ ALLOWED" if allowed else f"❌ BLOCKED: {error}"
        print(f"  Request #{i+1}: {status}")
    
    # Check remaining calls
    remaining = rate_limiter.get_remaining_calls(session_id)
    print(f"\n  Remaining calls:")
    print(f"    Per minute: {remaining['per_minute']}/{rate_limiter.max_per_minute}")
    print(f"    Per hour: {remaining['per_hour']}/{rate_limiter.max_per_hour}")
    
    print("\n✅ All security tests complete!")