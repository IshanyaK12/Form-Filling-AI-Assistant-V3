"""AI module initialization.

Exports main AI components for form filling assistance.
"""

from .model_manager import ModelManager, get_model_manager

__all__ = [
    "ModelManager",
    "get_model_manager",
]
