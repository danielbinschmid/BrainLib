from __future__ import annotations
from typing import TypeVar
from .vsa_implementation import VSAImplementation
from .vsa_plugin import VSAPluginDef, VSAPlugin, VSAPluginConfig
from .vsa_plugin_registry import NoSupportedPluginImplementationError
from brainlib.dsl import DSLFunctionDef


T = TypeVar("T")


class VSAPythonImplementation(VSAImplementation[T]):
    """Placeholder for VSA Python implementation specific features."""
