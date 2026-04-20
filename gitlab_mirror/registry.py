"""Mirror registry persistence service."""

import json
import os
from .config import Config


class Registry:
    """Handles mirror registry persistence operations."""
    
    def __init__(self, config=None):
        """Initialize registry service with configuration."""
        self.config = config or Config()
        self.registry_file = self.config.registry_file
        self._ensure_registry_dir()
    
    def _ensure_registry_dir(self):
        """Ensure registry directory exists."""
        registry_dir = os.path.dirname(self.registry_file)
        if not os.path.exists(registry_dir):
            os.makedirs(registry_dir)
    
    def load(self):
        """Load the mirror registry from JSON file."""
        if os.path.exists(self.registry_file):
            try:
                with open(self.registry_file, 'r') as f:
                    return json.load(f)
            except json.JSONDecodeError as e:
                print(f" Warning: Corrupted registry file, starting fresh: {e}")
                return {}
        return {}
    
    def save(self, data):
        """Save the mirror registry to JSON file."""
        try:
            with open(self.registry_file, 'w') as f:
                json.dump(data, f, indent=4)
        except Exception as e:
            print(f" Error saving registry: {e}")
    
    def get_mirrored_projects(self):
        """Get list of mirrored project names."""
        registry = self.load()
        return list(registry.keys())
    
    def is_mirrored(self, project_name):
        """Check if a project is already mirrored."""
        registry = self.load()
        return project_name in registry
    
    def get_project_info(self, project_name):
        """Get registry information for a specific project."""
        registry = self.load()
        return registry.get(project_name, {})
    
    def update_project(self, project_name, info):
        """Update registry information for a project."""
        registry = self.load()
        registry[project_name] = info
        self.save(registry)
    
    def remove_project(self, project_name):
        """Remove a project from the registry."""
        registry = self.load()
        if project_name in registry:
            del registry[project_name]
            self.save(registry)
            return True
        return False
    
    def clear_registry(self):
        """Clear the entire registry."""
        self.save({})
    
    def get_registry_stats(self):
        """Get statistics about the registry."""
        registry = self.load()
        return {
            'total_projects': len(registry),
            'mirrored_projects': len([p for p in registry.values() if p.get('mirrored', False)]),
            'registry_file': self.registry_file
        }
