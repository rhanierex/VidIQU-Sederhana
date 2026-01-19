"""
Cache Manager Module
SQLite-based caching untuk mempercepat aplikasi
"""

import sqlite3
import json
import time
import hashlib
from typing import Optional, Any, Dict
from functools import wraps
from pathlib import Path
from config.settings import settings

class CacheManager:
    """
    SQLite-based cache manager dengan TTL (Time To Live)
    
    Kenapa pakai cache?
    - Hemat quota API YouTube (gratis cuma 10k/day)
    - Response lebih cepat (tidak perlu tunggu API)
    - Bisa offline (data tersimpan lokal)
    """
    
    def __init__(self, db_path: str = None):
        """
        Initialize cache manager
        
        Args:
            db_path: Path ke database SQLite. Jika None, pakai default dari settings
        """
        self.db_path = db_path or settings.CACHE_DB_PATH
        
        # Ensure directory exists
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        
        # Connect to database
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        
        # Create tables jika belum ada
        self._create_tables()
    
    def _create_tables(self):
        """Create cache tables in database"""
        
        # Main cache table
        self.conn.execute('''
            CREATE TABLE IF NOT EXISTS cache (
                cache_key TEXT PRIMARY KEY,
                data TEXT NOT NULL,
                timestamp INTEGER NOT NULL,
                ttl INTEGER NOT NULL,
                hit_count INTEGER DEFAULT 0
            )
        ''')
        
        # Separate table untuk video stats (sering diakses)
        self.conn.execute('''
            CREATE TABLE IF NOT EXISTS video_cache (
                video_id TEXT PRIMARY KEY,
                stats TEXT NOT NULL,
                timestamp INTEGER NOT NULL,
                ttl INTEGER DEFAULT 3600
            )
        ''')
        
        # Index untuk performance
        self.conn.execute('''
            CREATE INDEX IF NOT EXISTS idx_timestamp 
            ON cache(timestamp)
        ''')
        
        self.conn.commit()
    
    def _generate_key(self, *args, **kwargs) -> str:
        """
        Generate unique cache key dari arguments
        
        Args:
            *args, **kwargs: Any arguments
            
        Returns:
            MD5 hash sebagai cache key
            
        Example:
            >>> key = cache._generate_key("youtube", keyword="python")
            >>> print(key)  # "a3f5b7c9..."
        """
        # Combine all arguments into string
        key_data = f"{args}{sorted(kwargs.items())}"
        
        # Hash dengan MD5 (cukup untuk cache key)
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def get(self, cache_key: str) -> Optional[Any]:
        """
        Get data dari cache
        
        Args:
            cache_key: Cache key
            
        Returns:
            Cached data jika ada dan valid, None jika expired/tidak ada
            
        Example:
            >>> data = cache.get("my_key")
            >>> if data:
            >>>     print("Cache hit!")
        """
        cursor = self.conn.execute(
            'SELECT data, timestamp, ttl, hit_count FROM cache WHERE cache_key = ?',
            (cache_key,)
        )
        
        row = cursor.fetchone()
        
        if row:
            data_json, timestamp, ttl, hit_count = row
            
            # Check jika expired
            if time.time() - timestamp < ttl:
                # Update hit count
                self.conn.execute(
                    'UPDATE cache SET hit_count = ? WHERE cache_key = ?',
                    (hit_count + 1, cache_key)
                )
                self.conn.commit()
                
                # Parse JSON dan return
                try:
                    return json.loads(data_json)
                except json.JSONDecodeError:
                    # Invalid JSON, delete cache
                    self.delete(cache_key)
                    return None
            else:
                # Expired, delete dari cache
                self.delete(cache_key)
        
        return None
    
    def set(self, cache_key: str, data: Any, ttl: int = None):
        """
        Set data ke cache
        
        Args:
            cache_key: Cache key
            data: Data yang akan di-cache (harus JSON-serializable)
            ttl: Time to live dalam seconds. Default dari settings
            
        Example:
            >>> cache.set("my_key", {"views": 1000}, ttl=3600)  # Cache 1 hour
        """
        if ttl is None:
            ttl = settings.CACHE_DEFAULT_TTL
        
        # Convert data to JSON
        try:
            data_json = json.dumps(data)
        except (TypeError, ValueError) as e:
            raise ValueError(f"Data must be JSON-serializable: {str(e)}")
        
        # Insert or replace
        self.conn.execute(
            '''INSERT OR REPLACE INTO cache 
               (cache_key, data, timestamp, ttl, hit_count) 
               VALUES (?, ?, ?, ?, 0)''',
            (cache_key, data_json, int(time.time()), ttl)
        )
        
        self.conn.commit()
    
    def delete(self, cache_key: str):
        """
        Delete specific cache entry
        
        Args:
            cache_key: Cache key yang akan dihapus
        """
        self.conn.execute('DELETE FROM cache WHERE cache_key = ?', (cache_key,))
        self.conn.commit()
    
    def clear_all(self):
        """Clear semua cache"""
        self.conn.execute('DELETE FROM cache')
        self.conn.execute('DELETE FROM video_cache')
        self.conn.commit()
    
    def clear_expired(self) -> int:
        """
        Clear semua expired cache entries
        
        Returns:
            Jumlah entries yang dihapus
        """
        current_time = int(time.time())
        
        # Get count before delete
        cursor = self.conn.execute(
            'SELECT COUNT(*) FROM cache WHERE timestamp + ttl < ?',
            (current_time,)
        )
        count = cursor.fetchone()[0]
        
        # Delete expired entries
        self.conn.execute(
            'DELETE FROM cache WHERE timestamp + ttl < ?',
            (current_time,)
        )
        
        self.conn.execute(
            'DELETE FROM video_cache WHERE timestamp + ttl < ?',
            (current_time,)
        )
        
        self.conn.commit()
        
        return count
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics
        
        Returns:
            Dictionary dengan stats cache
            
        Example:
            >>> stats = cache.get_stats()
            >>> print(stats['total_entries'])
            >>> print(stats['total_size_mb'])
        """
        # Count entries
        cursor = self.conn.execute('SELECT COUNT(*) FROM cache')
        total_entries = cursor.fetchone()[0]
        
        # Calculate total size
        cursor = self.conn.execute('SELECT SUM(LENGTH(data)) FROM cache')
        total_bytes = cursor.fetchone()[0] or 0
        
        # Count expired entries
        current_time = int(time.time())
        cursor = self.conn.execute(
            'SELECT COUNT(*) FROM cache WHERE timestamp + ttl < ?',
            (current_time,)
        )
        expired_count = cursor.fetchone()[0]
        
        # Get most hit entries
        cursor = self.conn.execute(
            'SELECT cache_key, hit_count FROM cache ORDER BY hit_count DESC LIMIT 5'
        )
        top_hits = cursor.fetchall()
        
        return {
            'total_entries': total_entries,
            'valid_entries': total_entries - expired_count,
            'expired_entries': expired_count,
            'total_size_bytes': total_bytes,
            'total_size_mb': round(total_bytes / 1024 / 1024, 2),
            'top_hits': [
                {'key': key[:20] + '...', 'hits': hits} 
                for key, hits in top_hits
            ]
        }
    
    def vacuum(self):
        """
        Optimize database (mengurangi ukuran file)
        Run ini secara periodic untuk performance
        """
        self.conn.execute('VACUUM')
        self.conn.commit()


def cached(ttl: int = None, key_prefix: str = ""):
    """
    Decorator untuk auto-caching function results
    
    Args:
        ttl: Time to live dalam seconds
        key_prefix: Prefix untuk cache key
        
    Example:
        >>> @cached(ttl=3600, key_prefix="youtube")
        >>> def get_video_data(video_id):
        >>>     # Expensive API call
        >>>     return data
        >>>
        >>> # First call: API request
        >>> data1 = get_video_data("abc123")
        >>>
        >>> # Second call: from cache (instant!)
        >>> data2 = get_video_data("abc123")
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Initialize cache manager
            cache = CacheManager()
            
            # Generate cache key
            cache_key = f"{key_prefix}:{func.__name__}:" + cache._generate_key(*args, **kwargs)
            
            # Try to get from cache
            cached_result = cache.get(cache_key)
            if cached_result is not None:
                return cached_result
            
            # Execute function
            result = func(*args, **kwargs)
            
            # Store in cache
            cache.set(cache_key, result, ttl)
            
            return result
        
        return wrapper
    
    return decorator


# Global cache instance
cache = CacheManager()


# === USAGE EXAMPLES ===
if __name__ == "__main__":
    """
    Test/Demo untuk cache manager
    Run: python utils/cache_manager.py
    """
    
    print("💾 Testing Cache Manager...\n")
    
    # Test 1: Basic Set/Get
    print("1️⃣ Testing Basic Cache Operations:")
    
    test_data = {
        'keyword': 'python tutorial',
        'views': 10000,
        'engagement': 5.5
    }
    
    cache.set('test_key', test_data, ttl=60)
    print(f"  ✅ Stored: {test_data}")
    
    retrieved = cache.get('test_key')
    print(f"  ✅ Retrieved: {retrieved}")
    print(f"  Match: {'✅ YES' if retrieved == test_data else '❌ NO'}")
    
    # Test 2: Cache Miss
    print("\n2️⃣ Testing Cache Miss:")
    missing = cache.get('non_existent_key')
    print(f"  Non-existent key: {missing}")
    print(f"  Correct: {'✅ YES' if missing is None else '❌ NO'}")
    
    # Test 3: TTL Expiration
    print("\n3️⃣ Testing TTL Expiration:")
    cache.set('expire_test', 'will expire', ttl=1)
    print(f"  Stored with TTL=1 second")
    
    immediate = cache.get('expire_test')
    print(f"  Immediate retrieval: {immediate}")
    
    print(f"  Waiting 2 seconds...")
    time.sleep(2)
    
    expired = cache.get('expire_test')
    print(f"  After expiration: {expired}")
    print(f"  Correct: {'✅ YES' if expired is None else '❌ NO'}")
    
    # Test 4: Cache Decorator
    print("\n4️⃣ Testing Cache Decorator:")
    
    @cached(ttl=60, key_prefix="test")
    def expensive_function(x, y):
        """Simulate expensive computation"""
        time.sleep(0.5)  # Simulate delay
        return x + y
    
    # First call (slow)
    start = time.time()
    result1 = expensive_function(10, 20)
    time1 = time.time() - start
    print(f"  First call: {result1} (took {time1:.2f}s)")
    
    # Second call (fast - from cache)
    start = time.time()
    result2 = expensive_function(10, 20)
    time2 = time.time() - start
    print(f"  Second call: {result2} (took {time2:.4f}s)")
    print(f"  Speedup: {time1/time2:.0f}x faster!")
    
    # Test 5: Cache Stats
    print("\n5️⃣ Testing Cache Stats:")
    stats = cache.get_stats()
    print(f"  Total entries: {stats['total_entries']}")
    print(f"  Valid entries: {stats['valid_entries']}")
    print(f"  Expired entries: {stats['expired_entries']}")
    print(f"  Total size: {stats['total_size_mb']} MB")
    
    # Test 6: Cleanup
    print("\n6️⃣ Testing Cleanup:")
    deleted = cache.clear_expired()
    print(f"  Deleted {deleted} expired entries")
    
    print("\n✅ All cache tests complete!")
    
    # Cleanup test database
    print("\n🧹 Cleaning up test cache...")
    cache.clear_all()