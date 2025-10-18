"""
Caching system for the Road Crack Detection application.
Supports multiple cache backends: memory, Redis, and filesystem.
"""
import hashlib
import json
import pickle
import time
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, Optional, Union
from cachetools import TTLCache
from config import config
from utils.logger import get_logger, log_cache_hit, log_cache_miss, log_cache_store

logger = get_logger("cache")

class CacheBackend(ABC):
    """Abstract base class for cache backends."""

    @abstractmethod
    def get(self, key: str) -> Any:
        """Get value from cache."""
        pass

    @abstractmethod
    def set(self, key: str, value: Any, ttl: int = None) -> None:
        """Set value in cache with optional TTL."""
        pass

    @abstractmethod
    def delete(self, key: str) -> None:
        """Delete value from cache."""
        pass

    @abstractmethod
    def exists(self, key: str) -> bool:
        """Check if key exists in cache."""
        pass

    @abstractmethod
    def clear(self) -> None:
        """Clear all cache entries."""
        pass

class MemoryCache(CacheBackend):
    """In-memory cache using TTLCache."""

    def __init__(self, max_size: int = 1000, default_ttl: int = 3600):
        self.max_size = max_size
        self.default_ttl = default_ttl
        self.cache = TTLCache(maxsize=max_size, ttl=default_ttl)

    def get(self, key: str) -> Any:
        """Get value from memory cache."""
        if key in self.cache:
            log_cache_hit(key, "memory")
            return self.cache[key]
        else:
            log_cache_miss(key, "memory")
            return None

    def set(self, key: str, value: Any, ttl: int = None) -> None:
        """Set value in memory cache."""
        if ttl is None:
            ttl = self.default_ttl
        self.cache[key] = value
        log_cache_store(key, "memory", ttl)

    def delete(self, key: str) -> None:
        """Delete value from memory cache."""
        if key in self.cache:
            del self.cache[key]
            logger.debug("Deleted from memory cache", cache_key=key)

    def exists(self, key: str) -> bool:
        """Check if key exists in memory cache."""
        return key in self.cache

    def clear(self) -> None:
        """Clear all memory cache entries."""
        self.cache.clear()
        logger.info("Memory cache cleared")

class FileSystemCache(CacheBackend):
    """Filesystem-based cache."""

    def __init__(self, cache_dir: str = ".cache", default_ttl: int = 3600):
        self.cache_dir = Path(cache_dir)
        self.default_ttl = default_ttl
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _get_cache_file_path(self, key: str) -> Path:
        """Get the file path for a cache key."""
        key_hash = hashlib.md5(key.encode()).hexdigest()
        return self.cache_dir / f"{key_hash}.cache"

    def _is_expired(self, cache_file: Path) -> bool:
        """Check if cache file is expired."""
        try:
            with open(cache_file, 'r') as f:
                metadata = json.load(f)
                if time.time() > metadata.get('expires_at', 0):
                    return True
        except (json.JSONDecodeError, KeyError, FileNotFoundError):
            return True
        return False

    def get(self, key: str) -> Any:
        """Get value from filesystem cache."""
        cache_file = self._get_cache_file_path(key)

        if not cache_file.exists() or self._is_expired(cache_file):
            log_cache_miss(key, "filesystem")
            return None

        try:
            with open(cache_file, 'r') as f:
                metadata = json.load(f)
                if time.time() > metadata.get('expires_at', 0):
                    cache_file.unlink()  # Delete expired file
                    log_cache_miss(key, "filesystem")
                    return None

                with open(cache_file.with_suffix('.data'), 'rb') as f:
                    value = pickle.load(f)
                    log_cache_hit(key, "filesystem")
                    return value
        except (json.JSONDecodeError, pickle.PickleError, FileNotFoundError) as e:
            logger.warning("Error reading cache file", cache_key=key, error=str(e))
            cache_file.unlink(missing_ok=True)
            log_cache_miss(key, "filesystem")
            return None

    def set(self, key: str, value: Any, ttl: int = None) -> None:
        """Set value in filesystem cache."""
        if ttl is None:
            ttl = self.default_ttl

        cache_file = self._get_cache_file_path(key)
        expires_at = time.time() + ttl

        # Save metadata
        metadata = {'expires_at': expires_at}
        with open(cache_file, 'w') as f:
            json.dump(metadata, f)

        # Save data
        data_file = cache_file.with_suffix('.data')
        with open(data_file, 'wb') as f:
            pickle.dump(value, f)

        log_cache_store(key, "filesystem", ttl)

    def delete(self, key: str) -> None:
        """Delete value from filesystem cache."""
        cache_file = self._get_cache_file_path(key)
        data_file = cache_file.with_suffix('.data')

        cache_file.unlink(missing_ok=True)
        data_file.unlink(missing_ok=True)
        logger.debug("Deleted from filesystem cache", cache_key=key)

    def exists(self, key: str) -> bool:
        """Check if key exists in filesystem cache."""
        cache_file = self._get_cache_file_path(key)
        return cache_file.exists() and not self._is_expired(cache_file)

    def clear(self) -> None:
        """Clear all filesystem cache entries."""
        for cache_file in self.cache_dir.glob("*.cache"):
            cache_file.unlink(missing_ok=True)
        for data_file in self.cache_dir.glob("*.data"):
            data_file.unlink(missing_ok=True)
        logger.info("Filesystem cache cleared")

class RedisCache(CacheBackend):
    """Redis-based cache."""

    def __init__(self, host: str = "localhost", port: int = 6379, db: int = 0,
                 password: str = "", default_ttl: int = 3600):
        try:
            import redis
            self.redis_client = redis.Redis(
                host=host, port=port, db=db, password=password, decode_responses=False
            )
            self.default_ttl = default_ttl
            # Test connection
            self.redis_client.ping()
            logger.info("Redis cache connected successfully")
        except ImportError:
            raise ImportError("Redis package not installed. Install with: pip install redis")
        except Exception as e:
            raise ConnectionError(f"Failed to connect to Redis: {e}")

    def get(self, key: str) -> Any:
        """Get value from Redis cache."""
        try:
            value = self.redis_client.get(key)
            if value is not None:
                log_cache_hit(key, "redis")
                return pickle.loads(value)
            else:
                log_cache_miss(key, "redis")
                return None
        except Exception as e:
            logger.error("Error getting from Redis cache", cache_key=key, error=str(e))
            return None

    def set(self, key: str, value: Any, ttl: int = None) -> None:
        """Set value in Redis cache."""
        if ttl is None:
            ttl = self.default_ttl

        try:
            pickled_value = pickle.dumps(value)
            self.redis_client.setex(key, ttl, pickled_value)
            log_cache_store(key, "redis", ttl)
        except Exception as e:
            logger.error("Error setting Redis cache", cache_key=key, error=str(e))

    def delete(self, key: str) -> None:
        """Delete value from Redis cache."""
        try:
            self.redis_client.delete(key)
            logger.debug("Deleted from Redis cache", cache_key=key)
        except Exception as e:
            logger.error("Error deleting from Redis cache", cache_key=key, error=str(e))

    def exists(self, key: str) -> bool:
        """Check if key exists in Redis cache."""
        try:
            return bool(self.redis_client.exists(key))
        except Exception as e:
            logger.error("Error checking Redis cache", cache_key=key, error=str(e))
            return False

    def clear(self) -> None:
        """Clear all Redis cache entries."""
        try:
            self.redis_client.flushdb()
            logger.info("Redis cache cleared")
        except Exception as e:
            logger.error("Error clearing Redis cache", error=str(e))

class CacheManager:
    """Main cache manager that handles different cache backends."""

    def __init__(self):
        self.cache_config = config.get("cache", {})
        self.enabled = self.cache_config.get("enabled", True)
        self.cache_type = self.cache_config.get("type", "memory")

        if not self.enabled:
            logger.info("Caching is disabled")
            return

        # Initialize cache backend
        if self.cache_type == "memory":
            memory_config = self.cache_config.get("memory", {})
            self.backend = MemoryCache(
                max_size=memory_config.get("max_size", 1000),
                default_ttl=memory_config.get("ttl", 3600)
            )
        elif self.cache_type == "filesystem":
            fs_config = self.cache_config.get("filesystem", {})
            self.backend = FileSystemCache(
                cache_dir=fs_config.get("cache_dir", ".cache"),
                default_ttl=fs_config.get("ttl", 3600)
            )
        elif self.cache_type == "redis":
            redis_config = self.cache_config.get("redis", {})
            self.backend = RedisCache(
                host=redis_config.get("host", "localhost"),
                port=redis_config.get("port", 6379),
                db=redis_config.get("db", 0),
                password=redis_config.get("password", ""),
                default_ttl=redis_config.get("ttl", 3600)
            )
        else:
            raise ValueError(f"Unsupported cache type: {self.cache_type}")

        logger.info("Cache manager initialized", cache_type=self.cache_type)

    def get(self, key: str) -> Any:
        """Get value from cache."""
        if not self.enabled:
            return None
        return self.backend.get(key)

    def set(self, key: str, value: Any, ttl: int = None) -> None:
        """Set value in cache."""
        if not self.enabled:
            return
        self.backend.set(key, value, ttl)

    def delete(self, key: str) -> None:
        """Delete value from cache."""
        if not self.enabled:
            return
        self.backend.delete(key)

    def exists(self, key: str) -> bool:
        """Check if key exists in cache."""
        if not self.enabled:
            return False
        return self.backend.exists(key)

    def clear(self) -> None:
        """Clear all cache entries."""
        if not self.enabled:
            return
        self.backend.clear()

    def generate_key(self, prefix: str, *args, **kwargs) -> str:
        """Generate a cache key from arguments."""
        key_parts = [prefix]

        # Add positional arguments
        for arg in args:
            if isinstance(arg, (str, int, float)):
                key_parts.append(str(arg))
            else:
                # For complex objects, use hash
                key_parts.append(str(hash(str(arg))))

        # Add keyword arguments (sorted for consistency)
        for k in sorted(kwargs.keys()):
            v = kwargs[k]
            if isinstance(v, (str, int, float)):
                key_parts.append(f"{k}:{v}")
            else:
                key_parts.append(f"{k}:{hash(str(v))}")

        return ":".join(key_parts)

# Global cache manager instance
cache_manager = CacheManager()

# Convenience functions
def get_cache(key: str) -> Any:
    """Get value from cache."""
    return cache_manager.get(key)

def set_cache(key: str, value: Any, ttl: int = None) -> None:
    """Set value in cache."""
    cache_manager.set(key, value, ttl)

def delete_cache(key: str) -> None:
    """Delete value from cache."""
    cache_manager.delete(key)

def cache_exists(key: str) -> bool:
    """Check if key exists in cache."""
    return cache_manager.exists(key)

def clear_cache() -> None:
    """Clear all cache entries."""
    cache_manager.clear()
