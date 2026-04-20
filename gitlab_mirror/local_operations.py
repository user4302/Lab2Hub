"""Local git repository operations service."""

import os
from .config import Config


class LocalOperations:
    """Handles local git repository operations.
    
    This service provides utilities for managing local git repositories,
    particularly for setting up GitHub remotes to enable 2-way synchronization
    between GitLab and GitHub. It operates on the current working directory
    and provides safe operations with proper error handling.
    
    The main use case is adding a 'github' remote to existing GitLab
    repositories, allowing developers to pull from GitHub while maintaining
    GitLab as the primary push target.
    
    Attributes:
        config: Configuration object containing URL templates and settings
    """
    
    def __init__(self, config=None):
        """Initialize local operations service with configuration.
        
        Args:
            config: Optional Config object, creates default if None
        """
        self.config = config or Config()
    
    def setup_github_remote(self, project_name):
        """Add GitHub remote to local git repository if in a git directory.
        
        This method enables 2-way synchronization by adding a GitHub remote
        to the local repository. It checks if we're in a git repository and
        if the 'github' remote already exists before attempting to add it.
        
        Args:
            project_name: Name of the GitHub repository to add as remote
            
        Returns:
            bool: True if remote was added or already exists, False otherwise
        """
        if os.path.exists(".git"):
            try:
                # Check if 'github' remote already exists to avoid duplicates
                result = os.popen('git remote get-url github 2>/dev/null').read().strip()
                if result:
                    print(f" 'github' remote already exists in local repository")
                    return True
                
                # Build GitHub URL and add the remote
                github_url = self.config.github_url_template.format(project=project_name)
                os.system(f"git remote add github {github_url}")
                print(f" Added 'github' remote to your local project.")
                return True
            except Exception as e:
                print(f" Warning: Could not add local remote: {e}")
                return False
        return False
    
    def is_git_repository(self):
        """Check if current directory is a git repository.
        
        Returns:
            bool: True if .git directory exists, False otherwise
        """
        return os.path.exists(".git")
    
    def get_remotes(self):
        """Get list of git remotes in current repository.
        
        Returns:
            list: List of remote names, empty list if not a git repository or error
        """
        if not self.is_git_repository():
            return []
        
        try:
            result = os.popen('git remote').read().strip()
            return result.split('\n') if result else []
        except:
            return []
    
    def get_remote_url(self, remote_name):
        """Get URL for a specific remote.
        
        Args:
            remote_name: Name of the remote to get URL for
            
        Returns:
            str: Remote URL if found, None otherwise
        """
        if not self.is_git_repository():
            return None
        
        try:
            result = os.popen(f'git remote get-url {remote_name} 2>/dev/null').read().strip()
            return result if result else None
        except:
            return None
    
    def remote_exists(self, remote_name):
        """Check if a remote exists.
        
        Args:
            remote_name: Name of the remote to check
            
        Returns:
            bool: True if remote exists, False otherwise
        """
        return remote_name in self.get_remotes()
    
    def add_remote(self, remote_name, url):
        """Add a new git remote.
        
        Args:
            remote_name: Name for the new remote
            url: URL for the remote repository
            
        Returns:
            bool: True if remote was added successfully, False otherwise
        """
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
        """Remove a git remote.
        
        Args:
            remote_name: Name of the remote to remove
            
        Returns:
            bool: True if remote was removed successfully, False otherwise
        """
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
