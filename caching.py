"""
Caching module for Slang Master API
Implements in-memory caching with TTL for frequently accessed data
"""

import json
import time
from typing import Any, Optional, Callable
from functools import wraps
import logging

logger = logging.getLogger(__name__)


class CacheEntry:
    """Represents a cached value with expiration"""
    
    def __init__(self, value: Any, ttl: int = 3600):
        self.value = value
        self.ttl = ttl
        self.created_at = time.time()
    
    def is_expired(self) -> bool:
        """Check if cache entry has expired"""
        return time.time() - self.created_at > self.ttl
    
    def get(self) -> Optional[Any]:
        """Get value if not expired, otherwise return None"""
        if self.is_expired():
            return None
        return self.value


class Cache:
    """Simple in-memory cache with TTL support"""
    
    def __init__(self, cleanup_interval: int = 300):
        self.store: dict[str, CacheEntry] = {}
        self.cleanup_interval = cleanup_interval
        self.last_cleanup = time.time()
    
    def set(self, key: str, value: Any, ttl: int = 3600) -> None:
        """Set a value in cache with TTL"""
        self.store[key] = CacheEntry(value, ttl)
        self._cleanup_if_needed()
        logger.debug(f"Cache set: {key} (TTL: {ttl}s)")
    
    def get(self, key: str) -> Optional[Any]:
        """Get a value from cache"""
        if key not in self.store:
            return None
        
        entry = self.store[key]
        value = entry.get()
        
        if value is None:
            del self.store[key]
            return None
        
        logger.debug(f"Cache hit: {key}")
        return value
    
    def delete(self, key: str) -> None:
        """Delete a key from cache"""
        if key in self.store:
            del self.store[key]
            logger.debug(f"Cache deleted: {key}")
    
    def clear(self) -> None:
        """Clear all cache"""
        self.store.clear()
        logger.info("Cache cleared")
    
    def _cleanup_if_needed(self) -> None:
        """Clean up expired entries periodically"""
        now = time.time()
        if now - self.last_cleanup < self.cleanup_interval:
            return
        
        expired_keys = [
            key for key, entry in self.store.items()
            if entry.is_expired()
        ]
        
        for key in expired_keys:
            del self.store[key]
        
        self.last_cleanup = now
        
        if expired_keys:
            logger.debug(f"Cache cleanup: removed {len(expired_keys)} expired entries")
    
    def get_stats(self) -> dict:
        """Get cache statistics"""
        expired_count = sum(
            1 for entry in self.store.values()
            if entry.is_expired()
        )
        
        return {
            "total_entries": len(self.store),
            "expired_entries": expired_count,
            "valid_entries": len(self.store) - expired_count
        }


# Global cache instance
_cache = Cache()


def cache_result(ttl: int = 3600, key_prefix: str = ""):
    """Decorator to cache function results"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def async_wrapper(*args, **kwargs) -> Any:
            # Generate cache key
            cache_key = f"{key_prefix or func.__name__}:{json.dumps({
                'args': str(args),
                'kwargs': str(sorted(kwargs.items()))
            }, default=str)}"
            
            # Try to get from cache
            cached_value = _cache.get(cache_key)
            if cached_value is not None:
                return cached_value
            
            # Call function
            result = await func(*args, **kwargs)
            
            # Store in cache
            _cache.set(cache_key, result, ttl)
            return result
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs) -> Any:
            # Generate cache key
            cache_key = f"{key_prefix or func.__name__}:{json.dumps({
                'args': str(args),
                'kwargs': str(sorted(kwargs.items()))
            }, default=str)}"
            
            # Try to get from cache
            cached_value = _cache.get(cache_key)
            if cached_value is not None:
                return cached_value
            
            # Call function
            result = func(*args, **kwargs)
            
            # Store in cache
            _cache.set(cache_key, result, ttl)
            return result
        
        # Return appropriate wrapper
        if hasattr(func, '__await__'):
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator


def invalidate_cache(pattern: str = "") -> None:
    """Invalidate cache entries matching a pattern"""
    if not pattern:
        _cache.clear()
        return
    
    keys_to_delete = [
        key for key in _cache.store.keys()
        if pattern in key
    ]
    
    for key in keys_to_delete:
        _cache.delete(key)
    
    logger.info(f"Cache invalidated: {len(keys_to_delete)} entries matching '{pattern}'")


def get_cache() -> Cache:
    """Get the global cache instance"""
    return _cache


# Cache keys for common queries
CACHE_KEYS = {
    'trending_songs': 'trending_songs',
    'trending_terms': 'trending_terms',
    'song_by_id': 'song:',
    'slang_term': 'slang_term:',
    'user_favorites': 'user_favorites:',
    'categories': 'categories'
}
