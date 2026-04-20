"""GitHub repository operations service."""

from .config import Config


class GitHubService:
    """Handles GitHub repository operations."""
    
    def __init__(self, github_client, github_user, config=None):
        """Initialize GitHub service with client and configuration."""
        self.gh = github_client
        self.gh_user = github_user
        self.config = config or Config()
    
    def create_or_get_repo(self, project_name):
        """Create GitHub repo if it doesn't exist, or return existing one."""
        try:
            repo = self.gh_user.get_repo(project_name)
            print(f" Found GitHub repo: {project_name}")
            print(f" Found GitHub repo: {project_name}")
            return repo
        except:
            try:
                print(f" Creating GitHub repo: {project_name}...")
                repo = self.gh_user.create_repo(
                    project_name, 
                    private=False,
                    description=f"Mirror of GitLab project {project_name}"
                )
                print(f" Created GitHub repo: {project_name}")
                return repo
            except Exception as e:
                print(f" Error creating GitHub repo {project_name}: {e}")
                return None
    
    def get_user(self):
        """Get the GitHub user instance."""
        return self.gh_user
    
    def get_client(self):
        """Get the GitHub client instance."""
        return self.gh
    
    def repo_exists(self, project_name):
        """Check if a GitHub repository exists."""
        try:
            self.gh_user.get_repo(project_name)
            return True
        except:
            return False
