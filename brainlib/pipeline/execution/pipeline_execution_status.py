from enum import Enum, auto


class PipelineExecutionStatus(Enum):
    PENDING = auto()
    RUNNING = auto()
    PAUSED = auto()
    FAILED = auto()
    SUCCESS = auto()
    INITIALIZING = auto()
