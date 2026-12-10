"""Simple file-based cache with TTL."""
import json
import time
from pathlib import Path
from typing import Any, Optional


class Cache:
    """Simple file-based cache with TTL (time-to-live).

    Caches data as JSON files in the cache directory.
    Each cache key is a separate file: {key}.json

    Uses file mtime (modification time) to check freshness.

    Attributes:
        cache_dir: Directory where cache files are stored

    Example:
        >>> cache = Cache(Path("/tmp/cache"))
        >>> cache.set("mykey", {"data": "value"})
        >>> data = cache.get("mykey", max_age=60)
        >>> print(data)
        {'data': 'value'}
    """

    def __init__(self, cache_dir: Path) -> None:
        """Initialize cache with directory.

        Args:
            cache_dir: Directory for cache files (will be created if needed)
        """
        self.cache_dir = cache_dir
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _cache_path(self, key: str) -> Path:
        """Get path to cache file for key.

        Args:
            key: Cache key

        Returns:
            Path to cache file
        """
        # Sanitize key to be filesystem-safe
        safe_key = "".join(c if c.isalnum() or c in "-_." else "_" for c in key)
        return self.cache_dir / f"{safe_key}.json"

    def get(self, key: str, max_age: int = 60) -> Optional[Any]:
        """Get cached data if fresh.

        Args:
            key: Cache key
            max_age: Maximum age in seconds (0 = return any cached data)

        Returns:
            Cached data if fresh, None if stale or missing

        Example:
            >>> data = cache.get("projects", max_age=300)
            >>> if data is None:
            ...     data = expensive_function()
            ...     cache.set("projects", data)
        """
        cache_path = self._cache_path(key)

        # Check if cache file exists
        if not cache_path.exists():
            return None

        # Check age
        if max_age > 0:
            age = time.time() - cache_path.stat().st_mtime
            if age > max_age:
                return None  # Stale

        # Load from cache
        try:
            with cache_path.open("r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            # Corrupted cache file
            return None

    def set(self, key: str, data: Any) -> None:
        """Save data to cache.

        Uses atomic write (temp file + rename) to prevent corruption.

        Args:
            key: Cache key
            data: Data to cache (must be JSON-serializable)

        Example:
            >>> cache.set("projects", [{"name": "Alpha", "path": "/alpha"}])
        """
        cache_path = self._cache_path(key)

        # Delete cache if data is None
        if data is None:
            if cache_path.exists():
                cache_path.unlink()
            return

        # Atomic write: temp file + rename
        temp_path = cache_path.with_suffix(".tmp")

        try:
            with temp_path.open("w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            # Atomic rename
            temp_path.replace(cache_path)
        except Exception:
            # Cleanup temp file on error
            if temp_path.exists():
                temp_path.unlink()
            raise

    def is_fresh(self, key: str, max_age: int) -> bool:
        """Check if cache is fresh without loading data.

        Args:
            key: Cache key
            max_age: Maximum age in seconds

        Returns:
            True if cache exists and is younger than max_age

        Example:
            >>> if not cache.is_fresh("projects", 300):
            ...     refresh_projects()
        """
        cache_path = self._cache_path(key)

        if not cache_path.exists():
            return False

        if max_age == 0:
            return True

        age = time.time() - cache_path.stat().st_mtime
        return age <= max_age

    def clear(self, key: Optional[str] = None) -> None:
        """Clear cache.

        Args:
            key: Specific key to clear, or None to clear all

        Example:
            >>> cache.clear("projects")  # Clear one key
            >>> cache.clear()  # Clear all cache
        """
        if key:
            cache_path = self._cache_path(key)
            if cache_path.exists():
                cache_path.unlink()
        else:
            # Clear all JSON files
            for cache_file in self.cache_dir.glob("*.json"):
                cache_file.unlink()
