"""Mirror registry persistence service."""

import json
import os
from .config import Config


class Registry:
    """Handles mirror registry persistence operations.
    
    This service provides persistent storage for mirror configuration
    and state using a JSON file. It tracks which projects have been
    mirrored, their GitHub URLs, and metadata for the mirroring workflow.
    
    Registry Structure:
        {
            "project_name": {
                "mirrored": bool,
                "gitlab_id": int,
                "github_repo_name": str,
                "github_url": str,
                "setup_date": str
            }
        }
    
    Attributes:
        config: Configuration object containing registry file path
        registry_file: Path to the JSON registry file
    """
    
    def __init__(self, config=None):
        """Initialize registry service with configuration.
        
        Args:
            config: Optional Config object, creates default if None
        """
        self.config = config or Config()
        self.registry_file = self.config.registry_file
        self._ensure_registry_dir()
    
    def _ensure_registry_dir(self):
        """Ensure registry directory exists for file storage.
        
        Creates the directory structure needed for the registry file
        if it doesn't already exist. This prevents write errors.
        """
        registry_dir = os.path.dirname(self.registry_file)
        if not os.path.exists(registry_dir):
            os.makedirs(registry_dir)
    
    def load(self):
        """Load the mirror registry from JSON file.
        
        Loads the registry data from disk with error handling for corrupted
        files. If the file doesn't exist or is corrupted, returns an empty
        registry to allow the application to continue.
        
        Returns:
            dict: Registry data mapping project names to mirror information
        """
        if os.path.exists(self.registry_file):
            try:
                with open(self.registry_file, 'r') as f:
                    return json.load(f)
            except json.JSONDecodeError as e:
                print(f" Warning: Corrupted registry file, starting fresh: {e}")
                return {}  # Start with empty registry on corruption
        return {}  # Return empty registry if file doesn't exist
    
    def save(self, data):
        """Save the mirror registry to JSON file.
        
        Persists the registry data to disk with pretty formatting for
        readability. Handles file system errors gracefully.
        
        Args:
            data: Registry data to save (dict mapping project names to info)
        """
        try:
            with open(self.registry_file, 'w') as f:
                json.dump(data, f, indent=4)  # Pretty format for debugging
        except Exception as e:
            print(f" Error saving registry: {e}")
    
    def get_mirrored_projects(self):
        """Get list of mirrored project names.
        
        Returns:
            list: List of project names that have registry entries
        """
        registry = self.load()
        return list(registry.keys())
    
    def is_mirrored(self, project_name):
        """Check if a project is already mirrored.
        
        Args:
            project_name: Name of the project to check
            
        Returns:
            bool: True if project exists in registry, False otherwise
        """
        registry = self.load()
        return project_name in registry
    
    def get_project_info(self, project_name):
        """Get registry information for a specific project.
        
        Args:
            project_name: Name of the project to retrieve info for
            
        Returns:
            dict: Project information from registry, empty dict if not found
        """
        registry = self.load()
        return registry.get(project_name, {})
    
    def update_project(self, project_name, info):
        """Update registry information for a project.
        
        This method performs a complete replacement of the project's
        registry entry with the provided information.
        
        Args:
            project_name: Name of the project to update
            info: Dictionary of project information to store
        """
        registry = self.load()
        registry[project_name] = info
        self.save(registry)
    
    def remove_project(self, project_name):
        """Remove a project from the registry.
        
        Args:
            project_name: Name of the project to remove
            
        Returns:
            bool: True if project was removed, False if not found
        """
        registry = self.load()
        if project_name in registry:
            del registry[project_name]
            self.save(registry)
            return True
        return False
    
    def clear_registry(self):
        """Clear the entire registry.
        
        Removes all entries from the registry by saving an empty
        dictionary. This is effectively a reset operation.
        """
        self.save({})
    
    def get_registry_stats(self):
        """Get statistics about the registry.
        
        Provides useful metrics about the registry state for
        debugging and monitoring purposes.
        
        Returns:
            dict: Statistics including total projects and file path
        """
        registry = self.load()
        return {
            'total_projects': len(registry),
            'mirrored_projects': len([p for p in registry.values() if p.get('mirrored', False)]),
            'registry_file': self.registry_file
        }
