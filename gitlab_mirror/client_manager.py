"""API client management for GitLab and GitHub."""

import gitlab
from github import Github, Auth
import sys
from .config import Config


class ClientManager:
    """Manages GitLab and GitHub API clients."""
    
    def __init__(self, config=None):
        """Initialize client manager with configuration."""
        self.config = config or Config()
        self.gl = None
        self.gh = None
        self.gh_user = None
        self._init_clients()
    
    def _init_clients(self):
        """Initialize GitLab and GitHub API clients."""
        try:
            # Initialize GitLab client
            gitlab_config = self.config.get_gitlab_config()
            self.gl = gitlab.Gitlab(
                gitlab_config['url'], 
                private_token=gitlab_config['private_token']
            )
            
            # Initialize GitHub client
            github_config = self.config.get_github_config()
            self.gh = Github(auth=Auth.Token(github_config['token']))
            self.gh_user = self.gh.get_user()
            
            # Test connections
            self.gl.auth()
            self.gh_user.get_repos().totalCount
            
        except Exception as e:
            print(f"Error initializing API clients: {e}")
            print("Please check your tokens and network connection.")
            sys.exit(1)
    
    def get_gitlab_client(self):
        """Get the GitLab client instance."""
        return self.gl
    
    def get_github_client(self):
        """Get the GitHub client instance."""
        return self.gh
    
    def get_github_user(self):
        """Get the GitHub user instance."""
        return self.gh_user
    
    def test_connections(self):
        """Test that both API connections are working."""
        try:
            # Test GitLab connection
            user = self.gl.user
            print(f"GitLab connected as: {user.username}")
            
            # Test GitHub connection
            repo_count = self.gh_user.get_repos().totalCount
            print(f"GitHub connected, repos: {repo_count}")
            
            return True
        except Exception as e:
            print(f"Connection test failed: {e}")
            return False
