"""GitLab project fetching and caching service."""

import json
import os
from .config import Config


class ProjectService:
    """Handles GitLab project fetching and caching operations."""
    
    def __init__(self, gitlab_client, config=None):
        """Initialize project service with GitLab client and configuration."""
        self.gl = gitlab_client
        self.config = config or Config()
        self.cached_projects = None
        self.cache_file = f".cache/gitlab_group_{self.config.group_id}.json"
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
    
    def get_projects(self, force_refresh=False):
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
                try:
                    choice = input("Use cached data? (Y/n): ").strip().lower()
                    if choice != 'n':
                        return cached
                    else:
                        print("Rescanning GitLab...")
                except (EOFError, KeyboardInterrupt):
                    # Default to using cache if input fails
                    return cached
        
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
