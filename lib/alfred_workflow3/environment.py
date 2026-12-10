"""Alfred environment variable handling."""
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass
class AlfredEnvironment:
    """Alfred environment variables and paths.

    Reads environment variables set by Alfred and provides typed access.
    Falls back to sensible defaults for testing outside Alfred.

    Attributes:
        workflow_bundleid: Workflow bundle ID (e.g., "com.example.workflow")
        workflow_name: Workflow display name
        workflow_version: Version from info.plist
        workflow_uid: Unique workflow ID
        workflow_cache: Path to workflow cache directory
        workflow_data: Path to workflow data directory
        alfred_version: Alfred version (e.g., "5.0.3")
        alfred_version_build: Alfred build number
        debug: Whether Alfred debugger is open

    Example:
        >>> env = AlfredEnvironment.from_env()
        >>> print(env.workflow_cache)
        PosixPath('/Users/me/Library/Caches/.../com.example.workflow')
    """

    workflow_bundleid: str
    workflow_name: str
    workflow_version: str
    workflow_uid: str
    workflow_cache: Path
    workflow_data: Path
    alfred_version: str
    alfred_version_build: int
    debug: bool

    @classmethod
    def from_env(cls, bundleid: Optional[str] = None) -> 'AlfredEnvironment':
        """Read Alfred environment from os.environ.

        Args:
            bundleid: Optional bundle ID override for testing

        Returns:
            AlfredEnvironment with values from environment variables
            or sensible defaults if not running in Alfred

        Example:
            >>> env = AlfredEnvironment.from_env()
            >>> # Or for testing:
            >>> env = AlfredEnvironment.from_env(bundleid="com.test.workflow")
        """
        # Read from environment with fallbacks
        bundleid = bundleid or os.getenv("alfred_workflow_bundleid", "com.unknown.workflow")
        name = os.getenv("alfred_workflow_name", "Unknown Workflow")
        version = os.getenv("alfred_workflow_version", "0.0.0")
        uid = os.getenv("alfred_workflow_uid", "user.workflow.unknown")
        alfred_version = os.getenv("alfred_version", "5.0")
        alfred_build = int(os.getenv("alfred_version_build", "0"))
        debug = os.getenv("alfred_debug", "0") == "1"

        # Get cache/data paths from env or construct default
        cache_path = os.getenv("alfred_workflow_cache")
        data_path = os.getenv("alfred_workflow_data")

        if cache_path:
            workflow_cache = Path(cache_path).expanduser()
        else:
            # Default cache location (macOS standard)
            workflow_cache = (
                Path.home()
                / "Library/Caches/com.runningwithcrayons.Alfred/Workflow Data"
                / bundleid
            )

        if data_path:
            workflow_data = Path(data_path).expanduser()
        else:
            # Default data location (macOS standard)
            workflow_data = (
                Path.home()
                / "Library/Application Support/Alfred/Workflow Data"
                / bundleid
            )

        return cls(
            workflow_bundleid=bundleid,
            workflow_name=name,
            workflow_version=version,
            workflow_uid=uid,
            workflow_cache=workflow_cache,
            workflow_data=workflow_data,
            alfred_version=alfred_version,
            alfred_version_build=alfred_build,
            debug=debug,
        )
