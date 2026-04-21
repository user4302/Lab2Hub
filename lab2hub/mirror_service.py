"""Core mirroring logic and synchronization service."""

import time
from .config import Config


class MirrorService:
    """Handles GitLab mirror setup and synchronization operations.
    
    This service provides the core mirroring functionality including:
    - Setting up GitLab push mirrors to GitHub repositories
    - Triggering immediate sync of existing content
    - Managing mirror registry for state persistence
    - Handling URL matching and retry logic for robust operations
    
    Attributes:
        gl: Authenticated GitLab API client
        config: Configuration object containing tokens and settings
        registry_service: Registry service for persistent state management
    """
    
    def __init__(self, gitlab_client, config=None, registry_service=None):
        """Initialize mirror service with GitLab client and configuration.
        
        Args:
            gitlab_client: Authenticated GitLab API client
            config: Optional Config object, creates default if None
            registry_service: Optional registry service for state persistence
        """
        self.gl = gitlab_client
        self.config = config or Config()
        self.registry_service = registry_service
    
    def trigger_mirror_sync(self, project_name, project_id, max_retries=3):
        """Trigger an immediate sync of the GitLab push mirror.
        
        Uses GitLab's mirror.sync() API endpoint to force immediate push of
        existing content to GitHub. Handles URL matching differences between
        repository names (spaces vs hyphens) and includes retry logic for
        timing issues and API rate limits.
        
        Args:
            project_name: Original GitLab project name
            project_id: GitLab project ID for API access
            max_retries: Number of retry attempts (default: 3)
            
        Returns:
            bool: True if sync was triggered successfully, False otherwise
        """
        for attempt in range(max_retries):
            try:
                # Get the GitLab project object
                gl_project = self.gl.projects.get(project_id)
                
                # Get the correct GitHub repo name from registry (handles renames)
                registry = self.registry_service.load() if self.registry_service else {}
                github_repo_name = project_name  # default fallback
                if project_name in registry:
                    github_repo_name = registry[project_name].get('github_repo_name', project_name)
                
                # Build the authenticated mirror URL
                mirror_url = self.config.mirror_url_template.format(
                    token=self.config.github_token,
                    project=github_repo_name
                )
                
                # Find the mirror and trigger sync with flexible URL matching
                existing_mirrors = gl_project.remote_mirrors.list()
                
                for mirror in existing_mirrors:
                    # Strategy 1: Try exact URL match
                    if mirror.url == mirror_url:
                        print(f"🔄 Triggering mirror sync for {project_name}...")
                        mirror.sync()
                        print(f"🚀 Mirror sync triggered for {project_name}")
                        print(f"    📦 Existing content should now sync to GitHub")
                        return True
                    # Strategy 2: Partial match - check if github repo name is in the URL
                    elif github_repo_name in mirror.url and "github.com" in mirror.url:
                        print(f"🔄 Triggering mirror sync for {project_name}...")
                        mirror.sync()
                        print(f"🚀 Mirror sync triggered for {project_name}")
                        print(f"    📦 Existing content should now sync to GitHub")
                        return True
                    # Strategy 3: URL ending match - extract repo name from mirror URL
                    elif mirror.url.endswith(f"/{github_repo_name}.git"):
                        print(f"🔄 Triggering mirror sync for {project_name}...")
                        mirror.sync()
                        print(f"🚀 Mirror sync triggered for {project_name}")
                        print(f"    📦 Existing content should now sync to GitHub")
                        return True
                
                # Retry logic for timing issues (mirror might not be ready yet)
                if attempt < max_retries - 1:
                    print(f"⏳ No mirror found yet, retrying in 2 seconds... (attempt {attempt + 1}/{max_retries})")
                    time.sleep(2)
                else:
                    print(f"❌ No mirror found to sync for {project_name}")
                
            except Exception as e:
                # Retry on API errors or rate limits
                if attempt < max_retries - 1:
                    print(f"⚠️  Error triggering sync, retrying in 2 seconds...: {e}")
                    time.sleep(2)
                else:
                    print(f"❌ Error triggering mirror sync for {project_name}: {e}")
        
        return False
    
    def setup_gitlab_mirror(self, project_name, project_id):
        """Setup GitLab push mirror for the project.
        
        Creates a GitLab remote mirror that automatically pushes commits
        to the GitHub repository. Handles existing mirrors by triggering
        sync instead of creating duplicates.
        
        Args:
            project_name: Name of the project (may be sanitized)
            project_id: GitLab project ID for API access
            
        Returns:
            bool: True if mirror setup succeeded, False otherwise
        """
        try:
            # Get the GitLab project object
            gl_project = self.gl.projects.get(project_id)
            
            # Build the authenticated mirror URL for GitLab to push to GitHub
            mirror_url = self.config.mirror_url_template.format(
                token=self.config.github_token,
                project=project_name
            )
            
            # Check if mirror already exists to avoid duplicates
            existing_mirrors = gl_project.remote_mirrors.list()
            for mirror in existing_mirrors:
                if mirror.url == mirror_url:
                    print(f"🔄 Mirror already exists for {project_name}")
                    print(f"🔄 Triggering sync for existing mirror...")
                    # Trigger sync to ensure existing content is pushed
                    sync_success = self.trigger_mirror_sync(project_name, project_id)
                    if sync_success:
                        print(f"✅ Existing mirror sync triggered successfully")
                        print(f"    📦 Existing content should now appear on GitHub")
                    else:
                        print(f"❌ Existing mirror sync failed")
                        print(f"    💡 Try manual sync or push a new commit to trigger")
                    return True
            
            # Create new mirror with GitLab API
            gl_project.remote_mirrors.create({
                'url': mirror_url, 
                'enabled': True  # Enable the mirror immediately
            })
            print(f"🔗 GitLab Push Mirror enabled for {project_name}")
            
            # Trigger sync immediately to push existing content to GitHub
            print(f"🔄 Triggering initial sync to push existing content...")
            sync_success = self.trigger_mirror_sync(project_name, project_id)
            if sync_success:
                print(f"✅ Initial mirror sync triggered successfully")
                print(f"    \ud83d\udce6 Existing content should now appear on GitHub")
            else:
                print(f"⚠️  Note: Mirror created but sync failed")
                print(f"    💡 Existing content will sync when new commits are pushed to GitLab")
            
            return True
            
        except Exception as e:
            print(f"❌ Error setting up GitLab mirror for {project_name}: {e}")
            return False
    
    def setup_complete_mirror(self, project_name, project_id, github_repo_name=None, github_service=None):
        """Complete mirror setup workflow for a project.
        
        Orchestrates the full mirror creation process:
        1. Ensures GitHub repository exists
        2. Sets up GitLab push mirror
        3. Registers the mirror in persistent storage
        
        Args:
            project_name: Original GitLab project name
            project_id: GitLab project ID for API access
            github_repo_name: Optional custom GitHub repo name
            github_service: GitHub service for repository operations
            
        Returns:
            bool: True if complete setup succeeded, False otherwise
        """
        github_repo_name = github_repo_name or project_name
        print(f"\n🔧 Setting up mirror for {project_name} -> {github_repo_name}...")
        
        # Step 1: Ensure GitHub repository exists, create if needed
        if github_service:
            repo = github_service.create_or_get_repo(github_repo_name)
            if not repo:
                print(f"❌ Failed to setup mirror for {project_name}: GitHub repo creation failed")
                return False
        
        # Step 2: Setup GitLab Push Mirror to the GitHub repository
        if not self.setup_gitlab_mirror(github_repo_name, project_id):
            print(f"❌ Failed to setup mirror for {project_name}: GitLab mirror setup failed")
            return False
        
        # Step 3: Save mirror information to registry for persistence
        if self.registry_service:
            registry = self.registry_service.load()
            registry[project_name] = {
                "mirrored": True, 
                "gitlab_id": project_id,
                "github_repo_name": github_repo_name,
                "github_url": self.config.github_url_template.format(project=github_repo_name),
                "setup_date": str(time.time())  # Unix timestamp for tracking
            }
            self.registry_service.save(registry)
        
        print(f"🎉 Successfully completed mirror setup for {project_name}")
        return True
