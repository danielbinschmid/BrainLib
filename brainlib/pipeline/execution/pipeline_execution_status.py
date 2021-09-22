from enum import Enum, auto


class PipelineExecutionStatus(Enum):
    """The different possible status of a MetaPipeline execution"""

    PENDING = "Pending"
    """Execution has not started yet"""
    RUNNING = "Running"
    """Execution is running"""
    PAUSED = "Paused"
    """Execution is paused"""
    FAILED = "Failed"
    """Execution has failed"""
    SUCCESS = "Success"
    """Execution has finished successfully"""
    INITIALIZING = "Initializing"
    """Initializing, execution starting soon"""
