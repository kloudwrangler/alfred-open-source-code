"""Path management for Alfred workflows."""
from pathlib import Path
from .environment import AlfredEnvironment


class WorkflowPaths:
    """Manage workflow directories and file paths.

    Provides clean API for accessing cache and data directories.
    Creates directories on-demand when accessed.

    Attributes:
        env: AlfredEnvironment with workflow paths

    Example:
        >>> env = AlfredEnvironment.from_env()
        >>> paths = WorkflowPaths(env)
        >>> cache_file = paths.cache_file("projects.json")
        >>> print(cache_file)
        PosixPath('/Users/me/Library/Caches/.../projects.json')
    """

    def __init__(self, env: AlfredEnvironment) -> None:
        """Initialize with Alfred environment.

        Args:
            env: AlfredEnvironment with workflow paths
        """
        self.env = env

    @property
    def cache_dir(self) -> Path:
        """Get cache directory, creating if needed.

        Returns:
            Path to workflow cache directory

        Example:
            >>> paths.cache_dir
            PosixPath('/Users/me/Library/Caches/.../com.example.workflow')
        """
        self.env.workflow_cache.mkdir(parents=True, exist_ok=True)
        return self.env.workflow_cache

    @property
    def data_dir(self) -> Path:
        """Get data directory, creating if needed.

        Returns:
            Path to workflow data directory

        Example:
            >>> paths.data_dir
            PosixPath('/Users/me/Library/Application Support/Alfred/...')
        """
        self.env.workflow_data.mkdir(parents=True, exist_ok=True)
        return self.env.workflow_data

    def cache_file(self, filename: str) -> Path:
        """Get path to file in cache directory.

        Args:
            filename: Name of cache file (e.g., "projects.json")

        Returns:
            Full path to cache file

        Example:
            >>> paths.cache_file("data.json")
            PosixPath('/Users/me/Library/Caches/.../data.json')
        """
        return self.cache_dir / filename

    def data_file(self, filename: str) -> Path:
        """Get path to file in data directory.

        Args:
            filename: Name of data file

        Returns:
            Full path to data file

        Example:
            >>> paths.data_file("settings.json")
            PosixPath('/Users/me/Library/Application Support/.../settings.json')
        """
        return self.data_dir / filename
