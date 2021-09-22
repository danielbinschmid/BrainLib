from dataclasses import dataclass, field

from brainlib.pipeline.execution import PipelineExecutor
from brainlib.pipeline.execution.base_pipeline_executor import BasePipelineExecutor


@dataclass
class Config:
    """Config for BrainLib

    Configures the BrainLib instance,
    especially the webserver
    """

    default_executor: PipelineExecutor = field(default_factory=BasePipelineExecutor)
    """Executor used to execute MetaPipelines"""
    host: str = "localhost"
    """Host on which the webserver ist started. Defaults to localhost. Use `0.0.0.0` if you want the ui to be publicly available"""
    port: int = 8080
    """Port on which the ui is started. Defaults to 8080."""
    start_webserver: bool = True
    """Configures if a webserver is started. Defaults to True"""
    log_webserver: bool = False
    """Activates / Deactivates webserver log, mainly used for debug during development"""
    pipeline_static_type_checks: bool = True
    """If true, the pipeline performs static type checking to guarantee that the inputs and outputs are compatible"""
    profiling_type_checking: bool = True
    """If true, type checking on the profiling results of the pipeline is performed"""
    profiling_interfere_types: bool = True
    """If True, profiling types are interfered, otherwise Any is used"""
    profiling_prefixes: bool = False
    """if True, prefixes are added to all profiling identifiers"""
