"""
Type definitions for VV-Cam application.
"""
from enum import Enum


class CaptureType(Enum):
    """Enumeration of capture source types."""
    WINDOW = "window"
    SCREEN = "screen"
    PLUGIN = "plugin"


class CaptureState(Enum):
    """Enumeration of capture states."""
    STOPPED = "stopped"
    STARTING = "starting"
    RUNNING = "running"
    STOPPING = "stopping"
    ERROR = "error"
