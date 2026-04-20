"""Local git repository operations service."""

import os
from .config import Config


class LocalOperations:
    """Handles local git repository operations."""
    
    def __init__(self, config=None):
        """Initialize local operations service with configuration."""
        self.config = config or Config()
    
    def setup_github_remote(self, project_name):
        """Add GitHub remote to local git repository if in a git directory."""
        if os.path.exists(".git"):
            try:
                # Check if remote already exists
                result = os.popen('git remote get-url github 2>/dev/null').read().strip()
                if result:
                    print(f" 'github' remote already exists in local repository")
                    return True
                
                github_url = self.config.github_url_template.format(project=project_name)
                os.system(f"git remote add github {github_url}")
                print(f" Added 'github' remote to your local project.")
                return True
            except Exception as e:
                print(f" Warning: Could not add local remote: {e}")
                return False
        return False
    
    def is_git_repository(self):
        """Check if current directory is a git repository."""
        return os.path.exists(".git")
    
    def get_remotes(self):
        """Get list of git remotes in current repository."""
        if not self.is_git_repository():
            return []
        
        try:
            result = os.popen('git remote').read().strip()
            return result.split('\n') if result else []
        except:
            return []
    
    def get_remote_url(self, remote_name):
        """Get URL for a specific remote."""
        if not self.is_git_repository():
            return None
        
        try:
            result = os.popen(f'git remote get-url {remote_name} 2>/dev/null').read().strip()
            return result if result else None
        except:
            return None
    
    def remote_exists(self, remote_name):
        """Check if a remote exists."""
        return remote_name in self.get_remotes()
    
    def add_remote(self, remote_name, url):
        """Add a new git remote."""
        if not self.is_git_repository():
            return False
        
        try:
            if self.remote_exists(remote_name):
                print(f" Remote '{remote_name}' already exists")
                return False
            
            os.system(f"git remote add {remote_name} {url}")
            print(f" Added remote '{remote_name}'")
            return True
        except Exception as e:
            print(f" Error adding remote '{remote_name}': {e}")
            return False
    
    def remove_remote(self, remote_name):
        """Remove a git remote."""
        if not self.is_git_repository():
            return False
        
        try:
            if not self.remote_exists(remote_name):
                print(f" Remote '{remote_name}' does not exist")
                return False
            
            os.system(f"git remote remove {remote_name}")
            print(f" Removed remote '{remote_name}'")
            return True
        except Exception as e:
            print(f" Error removing remote '{remote_name}': {e}")
            return False
