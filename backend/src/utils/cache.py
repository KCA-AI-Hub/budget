"""
Cache Utility
Provides caching mechanisms for performance optimization.
"""
from functools import wraps
from typing import Any, Dict, Optional, Callable
import hashlib
import json
import time
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class MemoryCache:
    """Simple in-memory cache implementation"""

    def __init__(self, default_ttl: int = 300):
        """
        Initialize memory cache.

        Args:
            default_ttl: Default time-to-live in seconds (5 minutes)
        """
        self._cache: Dict[str, Dict[str, Any]] = {}
        self.default_ttl = default_ttl
        self.stats = {
            'hits': 0,
            'misses': 0,
            'sets': 0,
            'deletes': 0,
            'evictions': 0
        }

    def _generate_key(self, key: str) -> str:
        """Generate cache key with optional namespace"""
        return f"cache:{key}"

    def _is_expired(self, entry: Dict[str, Any]) -> bool:
        """Check if cache entry is expired"""
        if entry.get('expires_at') is None:
            return False
        return time.time() > entry['expires_at']

    def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache.

        Args:
            key: Cache key

        Returns:
            Cached value or None if not found/expired
        """
        cache_key = self._generate_key(key)

        if cache_key not in self._cache:
            self.stats['misses'] += 1
            return None

        entry = self._cache[cache_key]

        if self._is_expired(entry):
            del self._cache[cache_key]
            self.stats['misses'] += 1
            self.stats['evictions'] += 1
            return None

        self.stats['hits'] += 1
        return entry['value']

    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """
        Set value in cache.

        Args:
            key: Cache key
            value: Value to cache
            ttl: Time-to-live in seconds (uses default if None)
        """
        cache_key = self._generate_key(key)
        ttl = ttl or self.default_ttl

        expires_at = time.time() + ttl if ttl > 0 else None

        self._cache[cache_key] = {
            'value': value,
            'expires_at': expires_at,
            'created_at': time.time()
        }

        self.stats['sets'] += 1

    def delete(self, key: str) -> bool:
        """
        Delete value from cache.

        Args:
            key: Cache key

        Returns:
            True if deleted, False if not found
        """
        cache_key = self._generate_key(key)

        if cache_key in self._cache:
            del self._cache[cache_key]
            self.stats['deletes'] += 1
            return True

        return False

    def clear(self) -> None:
        """Clear all cache entries"""
        self._cache.clear()
        logger.info("Cache cleared")

    def cleanup(self) -> int:
        """
        Remove expired entries.

        Returns:
            Number of entries removed
        """
        expired_keys = []
        current_time = time.time()

        for key, entry in self._cache.items():
            if (entry.get('expires_at') is not None and
                current_time > entry['expires_at']):
                expired_keys.append(key)

        for key in expired_keys:
            del self._cache[key]
            self.stats['evictions'] += 1

        if expired_keys:
            logger.info(f"Cache cleanup: removed {len(expired_keys)} expired entries")

        return len(expired_keys)

    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        total_requests = self.stats['hits'] + self.stats['misses']
        hit_rate = (self.stats['hits'] / total_requests * 100) if total_requests > 0 else 0

        return {
            'hits': self.stats['hits'],
            'misses': self.stats['misses'],
            'hit_rate': round(hit_rate, 2),
            'sets': self.stats['sets'],
            'deletes': self.stats['deletes'],
            'evictions': self.stats['evictions'],
            'size': len(self._cache),
            'memory_usage': self._estimate_memory_usage()
        }

    def _estimate_memory_usage(self) -> str:
        """Estimate memory usage of cache"""
        # Simple estimation - in production you'd use a more accurate method
        import sys
        total_size = sys.getsizeof(self._cache)

        for key, entry in self._cache.items():
            total_size += sys.getsizeof(key)
            total_size += sys.getsizeof(entry)
            total_size += sys.getsizeof(entry.get('value', ''))

        # Convert to human readable format
        if total_size < 1024:
            return f"{total_size} B"
        elif total_size < 1024 * 1024:
            return f"{total_size / 1024:.1f} KB"
        else:
            return f"{total_size / (1024 * 1024):.1f} MB"


# Global cache instance
cache = MemoryCache(default_ttl=300)  # 5 minutes default


def cache_result(ttl: int = 300, key_func: Optional[Callable] = None):
    """
    Decorator to cache function results.

    Args:
        ttl: Time-to-live in seconds
        key_func: Function to generate cache key (optional)

    Usage:
        @cache_result(ttl=600)
        def expensive_function(param1, param2):
            return expensive_computation(param1, param2)
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Generate cache key
            if key_func:
                cache_key = key_func(*args, **kwargs)
            else:
                # Default key generation
                key_parts = [func.__name__]
                key_parts.extend(str(arg) for arg in args)
                key_parts.extend(f"{k}={v}" for k, v in sorted(kwargs.items()))

                key_string = ":".join(key_parts)
                cache_key = hashlib.md5(key_string.encode()).hexdigest()

            # Try to get from cache
            cached_result = cache.get(cache_key)
            if cached_result is not None:
                logger.debug(f"Cache hit for {func.__name__}: {cache_key}")
                return cached_result

            # Execute function and cache result
            logger.debug(f"Cache miss for {func.__name__}: {cache_key}")
            result = func(*args, **kwargs)
            cache.set(cache_key, result, ttl)

            return result

        return wrapper
    return decorator


def invalidate_cache_pattern(pattern: str) -> int:
    """
    Invalidate cache entries matching pattern.

    Args:
        pattern: Pattern to match (simple string contains)

    Returns:
        Number of entries invalidated
    """
    keys_to_delete = []

    for key in cache._cache.keys():
        if pattern in key:
            keys_to_delete.append(key.replace("cache:", ""))

    deleted_count = 0
    for key in keys_to_delete:
        if cache.delete(key):
            deleted_count += 1

    logger.info(f"Invalidated {deleted_count} cache entries matching pattern: {pattern}")
    return deleted_count


def warm_cache():
    """
    Warm up cache with frequently accessed data.
    This should be called on application startup.
    """
    from services.dashboard_service import DashboardService
    from models import BusinessArea

    try:
        logger.info("Starting cache warm-up...")

        # Cache business areas (rarely change)
        business_areas = BusinessArea.query.all()
        cache.set("business_areas", business_areas, ttl=3600)  # 1 hour

        # Cache current year dashboard summary
        current_year = datetime.now().year
        summary = DashboardService.get_dashboard_summary(current_year)
        cache.set(f"dashboard_summary:{current_year}", summary, ttl=300)  # 5 minutes

        # Cache monthly trends for current year
        trends = DashboardService.get_monthly_trends(current_year)
        cache.set(f"monthly_trends:{current_year}", trends, ttl=600)  # 10 minutes

        logger.info("Cache warm-up completed successfully")

    except Exception as e:
        logger.error(f"Cache warm-up failed: {e}")


# Business-specific cache functions
def get_cached_dashboard_summary(year: int) -> Optional[Dict[str, Any]]:
    """Get cached dashboard summary"""
    return cache.get(f"dashboard_summary:{year}")


def set_cached_dashboard_summary(year: int, summary: Dict[str, Any]) -> None:
    """Cache dashboard summary"""
    cache.set(f"dashboard_summary:{year}", summary, ttl=300)  # 5 minutes


def get_cached_monthly_trends(year: int) -> Optional[Dict[str, Any]]:
    """Get cached monthly trends"""
    return cache.get(f"monthly_trends:{year}")


def set_cached_monthly_trends(year: int, trends: Dict[str, Any]) -> None:
    """Cache monthly trends"""
    cache.set(f"monthly_trends:{year}", trends, ttl=600)  # 10 minutes


def invalidate_dashboard_cache(year: Optional[int] = None) -> None:
    """Invalidate dashboard-related cache entries"""
    if year:
        cache.delete(f"dashboard_summary:{year}")
        cache.delete(f"monthly_trends:{year}")
        cache.delete(f"business_distribution:{year}")
        cache.delete(f"business_performance:{year}")
    else:
        # Invalidate all dashboard cache
        invalidate_cache_pattern("dashboard_")
        invalidate_cache_pattern("monthly_trends")
        invalidate_cache_pattern("business_")


def get_cache_middleware():
    """
    Flask middleware for cache management.
    Adds cache headers and cleanup.
    """
    def middleware(app):
        @app.before_request
        def before_request():
            # Periodic cache cleanup (every 100 requests)
            if cache.stats['hits'] % 100 == 0:
                cache.cleanup()

        @app.after_request
        def after_request(response):
            # Add cache statistics to response headers (for debugging)
            if app.config.get('DEBUG'):
                stats = cache.get_stats()
                response.headers['X-Cache-Hits'] = str(stats['hits'])
                response.headers['X-Cache-Misses'] = str(stats['misses'])
                response.headers['X-Cache-Hit-Rate'] = f"{stats['hit_rate']}%"

            return response

    return middleware


# Cache configuration for different environments
CACHE_CONFIGS = {
    'development': {
        'default_ttl': 60,  # 1 minute for faster development
        'cleanup_interval': 50
    },
    'testing': {
        'default_ttl': 10,  # 10 seconds for testing
        'cleanup_interval': 10
    },
    'production': {
        'default_ttl': 300,  # 5 minutes for production
        'cleanup_interval': 1000
    }
}


def configure_cache(environment: str = 'development'):
    """Configure cache based on environment"""
    config = CACHE_CONFIGS.get(environment, CACHE_CONFIGS['development'])

    global cache
    cache = MemoryCache(default_ttl=config['default_ttl'])

    logger.info(f"Cache configured for {environment} environment")
    logger.info(f"Default TTL: {config['default_ttl']} seconds")