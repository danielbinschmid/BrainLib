from enum import Enum, auto


class PipelineExecutionStatus(Enum):
    PENDING = auto()
    """Execution has not started yet"""
    RUNNING = auto()
    """Execution is running"""
    PAUSED = auto()
    """Execution is paused"""
    FAILED = auto()
    """Execution has failed"""
    SUCCESS = auto()
    """Execution has finished successfully"""
    INITIALIZING = auto()
    """Initializing, execution starting soon"""
