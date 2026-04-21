"""API client management for GitLab and GitHub."""

import gitlab
from github import Github, Auth
import sys
from .config import Config


class ClientManager:
    """Manages GitLab and GitHub API clients with connection validation.
    
    This class is responsible for initializing and managing the API clients
    for both GitLab and GitHub services. It handles authentication, connection
    testing, and provides access to the client instances for other services.
    
    Attributes:
        config: Configuration object containing tokens and settings
        gl: GitLab API client instance (python-gitlab)
        gh: GitHub API client instance (PyGithub)
        gh_user: GitHub authenticated user object
    """
    
    def __init__(self, config=None):
        """Initialize client manager with configuration.
        
        Creates the client manager and immediately initializes both API clients
        with connection validation. If initialization fails, the program exits
        with an error message.
        
        Args:
            config: Optional Config object, creates default if None
        """
        self.config = config or Config()
        
        # Client instances (initialized to None, set in _init_clients)
        self.gl = None  # GitLab client
        self.gh = None  # GitHub client
        self.gh_user = None  # GitHub authenticated user
        
        # Initialize clients immediately to fail fast on authentication issues
        self._init_clients()
    
    def _init_clients(self):
        """Initialize GitLab and GitHub API clients with connection validation.
        
        This method creates both API clients and performs immediate connection
        testing to ensure authentication is working. If any client fails to
        initialize or authenticate, the program exits with an error.
        
        Raises:
            SystemExit: If client initialization or authentication fails
        """
        try:
            # Initialize GitLab client using python-gitlab library
            gitlab_config = self.config.get_gitlab_config()
            self.gl = gitlab.Gitlab(
                gitlab_config['url'], 
                private_token=gitlab_config['private_token']
            )
            
            # Initialize GitHub client using PyGithub library with token authentication
            github_config = self.config.get_github_config()
            self.gh = Github(auth=Auth.Token(github_config['token']))
            self.gh_user = self.gh.get_user()  # Get authenticated user object
            
            # Test connections immediately to fail fast on authentication issues
            self.gl.auth()  # Test GitLab authentication
            self.gh_user.get_repos().totalCount  # Test GitHub API access
            
        except Exception as e:
            # Provide helpful error message for debugging authentication issues
            print(f"Error initializing API clients: {e}")
            print("Please check your tokens and network connection.")
            sys.exit(1)  # Exit with error code to prevent further execution
    
    def get_gitlab_client(self):
        """Get the GitLab client instance.
        
        Returns:
            gitlab.Gitlab: Authenticated GitLab API client
        """
        return self.gl
    
    def get_github_client(self):
        """Get the GitHub client instance.
        
        Returns:
            github.MainClass.Github: Authenticated GitHub API client
        """
        return self.gh
    
    def get_github_user(self):
        """Get the GitHub user instance.
        
        Returns:
            github.NamedUser.NamedUser: Authenticated GitHub user object
        """
        return self.gh_user
    
    def test_connections(self):
        """Test that both API connections are working and display connection info.
        
        This method performs a quick test of both API connections and displays
        useful information about the authenticated accounts. It's useful for
        debugging connection issues and verifying successful authentication.
        
        Returns:
            bool: True if both connections are working, False otherwise
        """
        try:
            # Test GitLab connection by fetching authenticated user info
            user = self.gl.user
            print(f"GitLab connected as: {user.username}")
            
            # Test GitHub connection by fetching repository count
            repo_count = self.gh_user.get_repos().totalCount
            print(f"GitHub connected, repos: {repo_count}")
            
            return True
        except Exception as e:
            print(f"Connection test failed: {e}")
            return False
