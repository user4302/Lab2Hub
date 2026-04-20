"""
GitLab to GitHub Mirror Manager

A Python CLI tool for managing GitLab to GitHub repository mirroring with 2-way synchronization support.
"""

__version__ = "1.0.0"
__author__ = "user4302"

from .manager import MirrorManager
from .cli import main

__all__ = ["MirrorManager", "main"]
