"""Core mirroring logic and synchronization service."""

import time
from .config import Config


class MirrorService:
    """Handles GitLab mirror setup and synchronization operations."""
    
    def __init__(self, gitlab_client, config=None, registry_service=None):
        """Initialize mirror service with GitLab client and configuration."""
        self.gl = gitlab_client
        self.config = config or Config()
        self.registry_service = registry_service
    
    def trigger_mirror_sync(self, project_name, project_id, max_retries=3):
        """Trigger an immediate sync of the GitLab push mirror.
        
        Uses GitLab's mirror.sync() API endpoint to force immediate push of
        existing content to GitHub. Handles URL matching differences and includes
        retry logic for timing issues.
        
        Args:
            project_name: GitLab project name
            project_id: GitLab project ID  
            max_retries: Number of retry attempts (default: 3)
            
        Returns:
            bool: True if sync was triggered successfully, False otherwise
        """
        for attempt in range(max_retries):
            try:
                gl_project = self.gl.projects.get(project_id)
                
                # Get the correct GitHub repo name from registry
                registry = self.registry_service.load() if self.registry_service else {}
                github_repo_name = project_name  # default fallback
                if project_name in registry:
                    github_repo_name = registry[project_name].get('github_repo_name', project_name)
                
                mirror_url = self.config.mirror_url_template.format(
                    token=self.config.github_token,
                    project=github_repo_name
                )
                
                # Find the mirror and trigger sync
                existing_mirrors = gl_project.remote_mirrors.list()
                
                for mirror in existing_mirrors:
                    # Try exact match first
                    if mirror.url == mirror_url:
                        print(f" Triggering mirror sync for {project_name}...")
                        mirror.sync()
                        print(f" Mirror sync triggered for {project_name}")
                        print(f"    Existing content should now sync to GitHub")
                        return True
                    # Try partial match - check if github repo name is in the URL
                    elif github_repo_name in mirror.url and "github.com" in mirror.url:
                        print(f" Triggering mirror sync for {project_name}...")
                        mirror.sync()
                        print(f" Mirror sync triggered for {project_name}")
                        print(f"    Existing content should now sync to GitHub")
                        return True
                    # Try another partial match - extract repo name from mirror URL
                    elif mirror.url.endswith(f"/{github_repo_name}.git"):
                        print(f" Triggering mirror sync for {project_name}...")
                        mirror.sync()
                        print(f" Mirror sync triggered for {project_name}")
                        print(f"    Existing content should now sync to GitHub")
                        return True
                
                if attempt < max_retries - 1:
                    print(f" No mirror found yet, retrying in 2 seconds... (attempt {attempt + 1}/{max_retries})")
                    time.sleep(2)
                else:
                    print(f" No mirror found to sync for {project_name}")
                
            except Exception as e:
                if attempt < max_retries - 1:
                    print(f" Error triggering sync, retrying in 2 seconds...: {e}")
                    time.sleep(2)
                else:
                    print(f" Error triggering mirror sync for {project_name}: {e}")
        
        return False
    
    def setup_gitlab_mirror(self, project_name, project_id):
        """Setup GitLab push mirror for the project."""
        try:
            gl_project = self.gl.projects.get(project_id)
            mirror_url = self.config.mirror_url_template.format(
                token=self.config.github_token,
                project=project_name
            )
            
            # Check if mirror already exists
            existing_mirrors = gl_project.remote_mirrors.list()
            for mirror in existing_mirrors:
                if mirror.url == mirror_url:
                    print(f" Mirror already exists for {project_name}")
                    print(f" Triggering sync for existing mirror...")
                    # Trigger sync to ensure existing content is pushed
                    sync_success = self.trigger_mirror_sync(project_name, project_id)
                    if sync_success:
                        print(f" Existing mirror sync triggered successfully")
                        print(f"    Existing content should now appear on GitHub")
                    else:
                        print(f" Existing mirror sync failed")
                        print(f"    Try manual sync or push a new commit to trigger")
                    return True
            
            # Create new mirror
            gl_project.remote_mirrors.create({
                'url': mirror_url, 
                'enabled': True
            })
            print(f" GitLab Push Mirror enabled for {project_name}")
            
            # Trigger sync immediately to push existing content
            print(f" Triggering initial sync to push existing content...")
            sync_success = self.trigger_mirror_sync(project_name, project_id)
            if sync_success:
                print(f" Initial mirror sync triggered successfully")
                print(f"    Existing content should now appear on GitHub")
            else:
                print(f" Note: Mirror created but sync failed")
                print(f"    Existing content will sync when new commits are pushed to GitLab")
            
            return True
            
        except Exception as e:
            print(f" Error setting up GitLab mirror for {project_name}: {e}")
            return False
    
    def setup_complete_mirror(self, project_name, project_id, github_repo_name=None, github_service=None):
        """Complete mirror setup workflow for a project."""
        github_repo_name = github_repo_name or project_name
        print(f"\n Setting up mirror for {project_name} -> {github_repo_name}...")
        
        # 1. Check if GitHub repo exists, create if not
        if github_service:
            repo = github_service.create_or_get_repo(github_repo_name)
            if not repo:
                print(f" Failed to setup mirror for {project_name}: GitHub repo creation failed")
                return False
        
        # 2. Setup GitLab Push Mirror
        if not self.setup_gitlab_mirror(github_repo_name, project_id):
            print(f" Failed to setup mirror for {project_name}: GitLab mirror setup failed")
            return False
        
        # 3. Save to Registry
        if self.registry_service:
            registry = self.registry_service.load()
            registry[project_name] = {
                "mirrored": True, 
                "gitlab_id": project_id,
                "github_repo_name": github_repo_name,
                "github_url": self.config.github_url_template.format(project=github_repo_name),
                "setup_date": str(time.time())
            }
            self.registry_service.save(registry)
        
        print(f" Successfully completed mirror setup for {project_name}")
        return True
