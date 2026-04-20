"""MirrorManager class for handling GitLab to GitHub mirroring operations."""

import gitlab
from github import Github, Auth
import json
import os
from consolemenu import SelectionMenu
import sys
from pathlib import Path

from .config import Config


class MirrorManager:
    """Main class for managing GitLab to GitHub mirrors."""
    
    def __init__(self, config=None, read_only=False):
        """Initialize the MirrorManager with configuration and API clients."""
        self.config = config or Config()
        self.read_only = read_only
        self.gl = None
        self.gh = None
        self.gh_user = None
        self.cached_projects = None
        self.cache_file = f".cache/gitlab_group_{self.config.group_id}.json"
        self._init_clients()
        self._ensure_cache_dir()
    
    def _sanitize_repo_name(self, name):
        """Sanitize repository name by replacing spaces with hyphens for GitHub compatibility."""
        return name.replace(' ', '-')
    
    def _ensure_cache_dir(self):
        """Ensure cache directory exists."""
        cache_dir = os.path.dirname(self.cache_file)
        if not os.path.exists(cache_dir):
            os.makedirs(cache_dir)
    
    def _load_cache(self):
        """Load projects from cache file."""
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'r') as f:
                    cache_data = json.load(f)
                    
                # Handle old format (array) vs new format (object with projects)
                if isinstance(cache_data, list):
                    # Old format
                    projects_list = cache_data
                    timestamp = "unknown"
                else:
                    # New format
                    projects_list = cache_data.get('projects', [])
                    timestamp = cache_data.get('timestamp', 'unknown')
                
                # Convert cached objects back to project-like objects
                projects = []
                for proj_data in projects_list:
                    project = type('Project', (), proj_data)()
                    projects.append(project)
                
                print(f" Loaded {len(projects)} projects from cache (created: {timestamp})")
                return projects
            except Exception as e:
                print(f" Warning: Could not load cache: {e}")
        return None
    
    def _save_cache(self, projects):
        """Save projects to cache file."""
        try:
            cache_data = {
                'timestamp': str(os.path.getctime(__file__) if os.path.exists(__file__) else "unknown"),
                'projects': []
            }
            
            for project in projects:
                proj_data = {
                    'id': project.id,
                    'name': project.name,
                    'full_path': getattr(project, 'full_path', project.name)
                }
                cache_data['projects'].append(proj_data)
            
            with open(self.cache_file, 'w') as f:
                json.dump(cache_data, f, indent=2)
            print(f" Saved {len(cache_data['projects'])} projects to cache")
        except Exception as e:
            print(f" Warning: Could not save cache: {e}")
    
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
            print(f"❌ Error initializing API clients: {e}")
            print("Please check your tokens and network connection.")
            sys.exit(1)
    
    def load_registry(self):
        """Load the mirror registry from JSON file."""
        if os.path.exists(self.config.registry_file):
            try:
                with open(self.config.registry_file, 'r') as f:
                    return json.load(f)
            except json.JSONDecodeError as e:
                print(f"⚠️ Warning: Corrupted registry file, starting fresh: {e}")
                return {}
        return {}
    
    def save_registry(self, data):
        """Save the mirror registry to JSON file."""
        try:
            with open(self.config.registry_file, 'w') as f:
                json.dump(data, f, indent=4)
        except Exception as e:
            print(f" Error saving registry: {e}")
    
    def get_gitlab_projects(self, force_refresh=False):
        """Get all projects from the GitLab group and its subgroups, with caching."""
        # Try to load from cache first (unless force refresh)
        if not force_refresh and self.cached_projects is not None:
            return self.cached_projects
        
        if not force_refresh:
            cached = self._load_cache()
            if cached:
                self.cached_projects = cached
                # Ask user if they want to use cache or rescan
                print(f"\n Found cached data from {len(cached)} projects")
                choice = input("Use cached data? (Y/n): ").strip().lower()
                if choice != 'n':
                    return cached
                else:
                    print("Rescanning GitLab...")
        
        # Cache miss or force refresh - fetch from GitLab
        try:
            group_id = int(self.config.group_id)
            print(f" Connecting to GitLab group ID: {group_id}")
            
            # Test basic connection first
            user = self.gl.user
            print(f" Connected as: {user.username}")
            
            # Try to get the group
            group = self.gl.groups.get(group_id)
            print(f" Found group: {group.name}")
            
            # Get all projects from this group and all subgroups recursively
            all_projects = []
            
            def get_projects_from_group(group_obj, path_prefix="", level=0):
                indent = "  " * level
                current_path = f"{path_prefix}/{group_obj.name}" if path_prefix else group_obj.name
                
                projects = group_obj.projects.list(all=True)
                print(f"{indent} Found {len(projects)} projects in {current_path}")
                
                for project in projects:
                    project.full_path = f"{current_path}/{project.name}"
                    print(f"{indent}  - {project.name} (ID: {project.id})")
                
                all_projects.extend(projects)
                
                # Get subgroups and recurse
                subgroups = group_obj.subgroups.list(all=True)
                print(f"{indent} Found {len(subgroups)} subgroups in {current_path}")
                
                for subgroup in subgroups:
                    try:
                        full_subgroup = self.gl.groups.get(subgroup.id)
                        get_projects_from_group(full_subgroup, current_path, level + 1)
                    except Exception as e:
                        print(f"{indent} Error accessing subgroup {subgroup.name}: {e}")
            
            get_projects_from_group(group)
            print(f"\n Total projects found across all subgroups: {len(all_projects)}")
            
            # Save to cache
            self._save_cache(all_projects)
            self.cached_projects = all_projects
            
            return all_projects
        except Exception as e:
            print(f" Error fetching GitLab projects: {e}")
            print(f"   Group ID: {self.config.group_id}")
            print(f"   GitLab URL: {self.config.get_gitlab_config()['url']}")
            print(f"   Token starts with: {self.config.gitlab_token[:10]}...")
            
            # Try to get user info to see if token works at all
            try:
                user = self.gl.user
                print(f"   Token works, connected as: {user.username}")
            except Exception as user_e:
                print(f"   Token authentication failed: {user_e}")
            
            return []
    
    def create_or_get_github_repo(self, project_name):
        """Create GitHub repo if it doesn't exist, or return existing one."""
        try:
            repo = self.gh_user.get_repo(project_name)
            print(f" Found GitHub repo: {project_name}")
            print(f"✔ Found GitHub repo: {project_name}")
            return repo
        except:
            try:
                print(f"🔨 Creating GitHub repo: {project_name}...")
                repo = self.gh_user.create_repo(
                    project_name, 
                    private=False,
                    description=f"Mirror of GitLab project {project_name}"
                )
                print(f"✅ Created GitHub repo: {project_name}")
                return repo
            except Exception as e:
                print(f"❌ Error creating GitHub repo {project_name}: {e}")
                return None
    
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
        import time
        
        for attempt in range(max_retries):
            try:
                gl_project = self.gl.projects.get(project_id)
                
                # Get the correct GitHub repo name from registry
                registry = self.load_registry()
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
                        print(f"🔄 Triggering mirror sync for {project_name}...")
                        mirror.sync()
                        print(f"✅ Mirror sync triggered for {project_name}")
                        print(f"   📦 Existing content should now sync to GitHub")
                        return True
                    # Try partial match - check if github repo name is in the URL
                    elif github_repo_name in mirror.url and "github.com" in mirror.url:
                        print(f"🔄 Triggering mirror sync for {project_name}...")
                        mirror.sync()
                        print(f"✅ Mirror sync triggered for {project_name}")
                        print(f"   📦 Existing content should now sync to GitHub")
                        return True
                    # Try another partial match - extract repo name from mirror URL
                    elif mirror.url.endswith(f"/{github_repo_name}.git"):
                        print(f"🔄 Triggering mirror sync for {project_name}...")
                        mirror.sync()
                        print(f"✅ Mirror sync triggered for {project_name}")
                        print(f"   📦 Existing content should now sync to GitHub")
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
                    print(f"ℹ️ Mirror already exists for {project_name}")
                    print(f"🔄 Triggering sync for existing mirror...")
                    # Trigger sync to ensure existing content is pushed
                    sync_success = self.trigger_mirror_sync(project_name, project_id)
                    if sync_success:
                        print(f"✅ Existing mirror sync triggered successfully")
                        print(f"   📦 Existing content should now appear on GitHub")
                    else:
                        print(f"❌ Existing mirror sync failed")
                        print(f"   💡 Try manual sync or push a new commit to trigger")
                    return True
            
            # Create new mirror
            gl_project.remote_mirrors.create({
                'url': mirror_url, 
                'enabled': True
            })
            print(f"✅ GitLab Push Mirror enabled for {project_name}")
            
            # Trigger sync immediately to push existing content
            print(f"🔄 Triggering initial sync to push existing content...")
            sync_success = self.trigger_mirror_sync(project_name, project_id)
            if sync_success:
                print(f"✅ Initial mirror sync triggered successfully")
                print(f"   📦 Existing content should now appear on GitHub")
            else:
                print(f"⚠️ Note: Mirror created but sync failed")
                print(f"   ⏳ Existing content will sync when new commits are pushed to GitLab")
            
            return True
            
        except Exception as e:
            print(f"❌ Error setting up GitLab mirror for {project_name}: {e}")
            return False
    
        
    def setup_local_remote(self, project_name):
        """Add GitHub remote to local git repository if in a git directory."""
        if os.path.exists(".git"):
            try:
                # Check if remote already exists
                result = os.popen('git remote get-url github 2>/dev/null').read().strip()
                if result:
                    print(f"⚠️ 'github' remote already exists in local repository")
                    return True
                
                github_url = self.config.github_url_template.format(project=project_name)
                os.system(f"git remote add github {github_url}")
                print(f"🔗 Added 'github' remote to your local project.")
                return True
            except Exception as e:
                print(f"⚠️ Warning: Could not add local remote: {e}")
                return False
        return False
    
    def setup_mirror(self, project_name, project_id, github_repo_name=None):
        """Complete mirror setup workflow for a project."""
        github_repo_name = github_repo_name or project_name
        print(f"\n🚀 Setting up mirror for {project_name} -> {github_repo_name}...")
        
        # 1. Check if GitHub repo exists, create if not
        repo = self.create_or_get_github_repo(github_repo_name)
        if not repo:
            print(f"❌ Failed to setup mirror for {project_name}: GitHub repo creation failed")
            return False
        
        # 2. Setup GitLab Push Mirror
        if not self.setup_gitlab_mirror(github_repo_name, project_id):
            print(f"❌ Failed to setup mirror for {project_name}: GitLab mirror setup failed")
            return False
        
        # 3. Local Setup for 2-Way (Safe Pulling)
        self.setup_local_remote(github_repo_name)
        
        # 4. Save to Registry
        registry = self.load_registry()
        registry[project_name] = {
            "mirrored": True, 
            "gitlab_id": project_id,
            "github_repo_name": github_repo_name,
            "github_url": self.config.github_url_template.format(project=github_repo_name),
            "setup_date": str(os.path.getctime(__file__) if os.path.exists(__file__) else "unknown")
        }
        self.save_registry(registry)
        
        print(f"✅ Successfully completed mirror setup for {project_name}")
        return True
    
    def run_sync_mode(self, force_refresh=False):
        """Run interactive sync mode for existing mirrored projects.
        
        Provides a dedicated interface to select and trigger sync for existing
        mirrors. Shows only projects that are already mirrored and allows
        batch selection for immediate sync operations.
        
        Args:
            force_refresh: Whether to force refresh GitLab project cache
        """
        print("\n" + "=" * 50)
        print("SYNC MODE - Trigger Mirror Updates")
        print("=" * 50)
        print("This mode allows you to trigger sync for existing mirrors")
        print("to push existing content to GitHub immediately.\n")
        
        while True:
            try:
                projects = self.get_gitlab_projects(force_refresh=force_refresh)
                force_refresh = False  # Reset after first call
                
                if not projects:
                    print(" No projects found or failed to fetch projects.")
                    return
                
                registry = self.load_registry()
                mirrored_projects = [p for p in projects if p.name in registry]
                
                if not mirrored_projects:
                    print(" No mirrored projects found. You need to set up mirrors first.")
                    return
                
                # Create numbered options for mirrored projects only
                options = []
                project_map = {}
                
                for p in mirrored_projects:
                    display_name = getattr(p, 'full_path', p.name)
                    option_text = f"{display_name}"
                    options.append(option_text)
                    project_map[option_text] = (p.name, p.id)
                
                menu_title = "Select mirrored projects to SYNC (enter numbers separated by commas)"
                
                # Display numbered list
                print(f"\n{menu_title}")
                print("=" * len(menu_title))
                for i, option in enumerate(options, 1):
                    p_name, p_id = project_map[option]
                    github_info = registry[p_name]
                    github_url = github_info.get('github_url', 'Unknown')
                    print(f"{i:2d}. {option} -> {github_url}")
                print("\nEnter selection (comma-separated), or press Enter to exit:")
                
                user_input = input("> ").strip()
                
                if not user_input:
                    print(" Goodbye!")
                    break
                
                selected_indices = self._parse_multiple_selections(user_input, len(options))
                
                if not selected_indices:
                    print(" Invalid selection. Please try again.")
                    input("Press Enter to continue...")
                    continue
                
                selected_projects = []
                for option_index in selected_indices:
                    selected_label = options[option_index]
                    p_name, p_id = project_map[selected_label]
                    selected_projects.append((p_name, p_id))
                
                print(f"\n Selected {len(selected_projects)} project(s) for sync:")
                for p_name, p_id in selected_projects:
                    github_info = registry[p_name]
                    github_url = github_info.get('github_url', 'Unknown')
                    print(f"  - {p_name} -> {github_url}")
                
                confirm = input(f"\n Trigger sync for all {len(selected_projects)} selected projects? (Y/n): ").strip().lower()
                if confirm == 'n':
                    input("\nPress Enter to return to menu...")
                    continue
                
                # Process each selected project
                for p_name, p_id in selected_projects:
                    print(f"\n🔄 Syncing {p_name}...")
                    success = self.trigger_mirror_sync(p_name, p_id)
                    if success:
                        print(f"✅ Sync triggered successfully for {p_name}")
                    else:
                        print(f"❌ Sync failed for {p_name}")
                
                input("\nPress Enter to continue...")
                
            except KeyboardInterrupt:
                print("\n Goodbye!")
                break
            except Exception as e:
                print(f" Unexpected error: {e}")
                input("\nPress Enter to continue or Ctrl+C to exit...")
    
    def _parse_multiple_selections(self, user_input, max_options):
        """Parse comma-separated or range-based selections."""
        import itertools
        
        try:
            # Handle empty input
            if not user_input.strip():
                return []
            
            # Parse ranges and individual numbers
            indexes = []
            parts = user_input.split(',')
            
            for part in parts:
                part = part.strip()
                if '-' in part:
                    # Handle range like "1-4"
                    start, end = map(int, part.split('-'))
                    start = max(1, start)  # Ensure at least 1
                    end = min(max_options, end)  # Ensure within bounds
                    indexes.extend(range(start, end + 1))
                else:
                    # Handle individual number
                    num = int(part)
                    if 1 <= num <= max_options:
                        indexes.append(num)
            
            # Convert to 0-based indices and remove duplicates
            return sorted(set([i - 1 for i in indexes]))
        except (ValueError, IndexError):
            return []
    
    def run_cli(self, force_refresh=False):
        """Main CLI interactive loop."""
        while True:
            try:
                projects = self.get_gitlab_projects(force_refresh=force_refresh)
                # Reset force_refresh after first call
                force_refresh = False
                
                if not projects:
                    print("❌ No projects found or failed to fetch projects.")
                    return
                
                registry = self.load_registry()
                
                # Create numbered options manually to control numbering
                options = []
                project_map = {}
                
                # Add projects (they become options 0, 1, 2...)
                for p in projects:
                    status = "[MIRRORED]" if p.name in registry else "[NEW]"
                    # Use full_path if available, otherwise just name
                    display_name = getattr(p, 'full_path', p.name)
                    option_text = f"{status} {display_name}"
                    options.append(option_text)
                    project_map[option_text] = (p.name, p.id)
                
                menu_title = "Select projects to Mirror to GitHub (enter numbers separated by commas, e.g. 1,2,3 or 1-3)"
                if self.read_only:
                    menu_title = "Select projects to VIEW (Read-Only Mode) (enter numbers separated by commas)"
                
                # Display numbered list
                print(f"\n{menu_title}")
                print("=" * len(menu_title))
                for i, option in enumerate(options, 1):
                    print(f"{i:2d}. {option}")
                print("\nEnter selection (comma-separated, e.g. 1,2,3 or 1-3), or press Enter to exit:")
                
                user_input = input("> ").strip()
                
                # Check if user wants to exit
                if not user_input:
                    print(" Goodbye!")
                    break
                
                # Parse the selection
                selected_indices = self._parse_multiple_selections(user_input, len(options))
                
                if not selected_indices:
                    print(" Invalid selection. Please try again.")
                    input("Press Enter to continue...")
                    continue
                
                selected_projects = []
                for option_index in selected_indices:
                    selected_label = options[option_index]
                    p_name, p_id = project_map[selected_label]
                    selected_projects.append((p_name, p_id))
                
                print(f"\n Selected {len(selected_projects)} project(s):")
                for p_name, p_id in selected_projects:
                    print(f"  - {p_name} (ID: {p_id})")
                
                if self.read_only:
                    # Read-only mode: show info for all selected projects
                    for p_name, p_id in selected_projects:
                        print(f"\n READ-ONLY: Project '{p_name}' (ID: {p_id})")
                        print(f"   Status: {'Already mirrored' if p_name in registry else 'Not mirrored'}")
                        if p_name in registry:
                            print(f"   GitHub URL: {registry[p_name].get('github_url', 'Unknown')}")
                        
                        # Show current and ask for custom name
                        default_name = self._sanitize_repo_name(p_name)
                        custom_name = input(f"   GitHub repo name [{default_name}]: ").strip()
                        final_name = custom_name if custom_name else default_name
                        
                        print(f"   Would setup mirror to: {self.config.github_url_template.format(project=final_name)}")
                        if custom_name:
                            print(f"   Note: Repository will be renamed from '{p_name}' to '{final_name}'")
                    
                    input("\nPress Enter to return to menu...")
                else:
                    # Ask if user wants to process all selected projects
                    confirm = input(f"\n Process all {len(selected_projects)} selected projects? (Y/n): ").strip().lower()
                    if confirm == 'n':
                        input("\nPress Enter to return to menu...")
                        continue
                    
                    # Process each selected project
                    for p_name, p_id in selected_projects:
                        if p_name in registry:
                            reconfirm = input(f"\n {p_name} is already mirrored. Do you want to re-configure it? (y/N): ")
                            if reconfirm.lower() != 'y':
                                print(f"   Skipping {p_name}")
                                continue
                        
                        # Ask for custom GitHub repo name
                        default_name = self._sanitize_repo_name(p_name)
                        custom_name = input(f"\n GitHub repo name for '{p_name}' [{default_name}]: ").strip()
                        github_repo_name = custom_name if custom_name else default_name
                        
                        if custom_name:
                            print(f"   Repository will be renamed from '{p_name}' to '{github_repo_name}'")
                        
                        success = self.setup_mirror(p_name, p_id, github_repo_name)
                        if not success:
                            print(f"   Failed to setup mirror for {p_name}")
                    
                    input("\nPress Enter to return to menu...")
                    
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Unexpected error: {e}")
                input("\nPress Enter to continue or Ctrl+C to exit...")
