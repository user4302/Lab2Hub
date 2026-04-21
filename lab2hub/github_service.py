"""GitHub repository operations service."""

from .config import Config


class GitHubService:
    """Handles GitHub repository operations for mirroring.
    
    This service provides a high-level interface for GitHub repository
    operations needed for the mirroring workflow. It handles repository
    creation, existence checking, and provides access to GitHub clients.
    
    Attributes:
        gh: GitHub API client instance (PyGithub)
        gh_user: Authenticated GitHub user object
        config: Configuration object containing settings
    """
    
    def __init__(self, github_client, github_user, config=None):
        """Initialize GitHub service with client and configuration.
        
        Args:
            github_client: Authenticated GitHub API client
            github_user: Authenticated GitHub user object
            config: Optional Config object, creates default if None
        """
        self.gh = github_client
        self.gh_user = github_user
        self.config = config or Config()
    
    def create_or_get_repo(self, project_name):
        """Create GitHub repo if it doesn't exist, or return existing one.
        
        This method implements a get-or-create pattern for repositories.
        It first attempts to retrieve an existing repository, and if
        that fails, creates a new one. This ensures idempotent operations.
        
        Args:
            project_name: Name of the GitHub repository to create or retrieve
            
        Returns:
            github.Repository.Repository: GitHub repository object if successful
            None: If repository creation fails
        """
        try:
            # Try to get existing repository first
            repo = self.gh_user.get_repo(project_name)
            print(f"🔍 Found GitHub repo: {project_name}")
            return repo
        except:
            # Repository doesn't exist, create it
            try:
                print(f"🏗️  Creating GitHub repo: {project_name}...")
                repo = self.gh_user.create_repo(
                    project_name, 
                    private=False,  # Create public repositories for mirroring
                    description=f"Mirror of GitLab project {project_name}"
                )
                print(f"✅ Created GitHub repo: {project_name}")
                return repo
            except Exception as e:
                print(f"❌ Error creating GitHub repo {project_name}: {e}")
                return None
    
    def get_user(self):
        """Get the GitHub user instance.
        
        Returns:
            github.NamedUser.NamedUser: Authenticated GitHub user object
        """
        return self.gh_user
    
    def get_client(self):
        """Get the GitHub client instance.
        
        Returns:
            github.MainClass.Github: Authenticated GitHub API client
        """
        return self.gh
    
    def repo_exists(self, project_name):
        """Check if a GitHub repository exists.
        
        This method provides a simple boolean check for repository
        existence without raising exceptions for missing repos.
        
        Args:
            project_name: Name of the repository to check
            
        Returns:
            bool: True if repository exists, False otherwise
        """
        try:
            self.gh_user.get_repo(project_name)
            return True
        except:
            return False
