"""
Lab2Hub - GitLab to GitHub Mirror Manager

A Python CLI tool for managing GitLab to GitHub repository mirroring with 2-way synchronization support.

This package provides a comprehensive solution for:
- Interactive CLI for project selection and mirroring
- Automatic GitHub repository creation
- GitLab push mirror configuration
- 2-way synchronization with local git remotes
- Persistent state management with JSON registry
- Batch operations and flexible project selection

Main Components:
- MirrorManager: Core orchestration class
- main(): CLI entry point function
- Various service classes for API operations

Example Usage:
    from lab2hub import MirrorManager, main
    
    # Programmatic usage
    manager = MirrorManager()
    projects = manager.get_gitlab_projects()
    
    # CLI usage
    main()  # Runs the interactive CLI

Author: user4302
Version: 1.0.0
License: MIT
"""

# Package metadata
__version__ = "1.0.0"
__author__ = "user4302"
__license__ = "MIT"
__description__ = "GitLab to GitHub repository mirroring with 2-way sync"

# Import primary public API components
from .manager import MirrorManager
from .cli import main

# Define public API for clean imports
__all__ = [
    "MirrorManager",  # Main orchestration class
    "main",           # CLI entry point
    "__version__",    # Package version
    "__author__"      # Package author
]
