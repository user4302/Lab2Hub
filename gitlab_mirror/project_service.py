"""GitLab project fetching and caching service."""

import json
import os
from .config import Config


class ProjectService:
    """Handles GitLab project fetching and caching operations.
    
    This service is responsible for discovering and caching GitLab projects
    from a specified group and all its subgroups. It implements a caching
    mechanism to avoid repeated API calls and provides recursive traversal
    of nested group structures.
    
    Attributes:
        gl: Authenticated GitLab API client
        config: Configuration object containing group ID and settings
        cached_projects: In-memory cache of fetched projects
        cache_file: Path to JSON cache file for persistence
    """
    
    def __init__(self, gitlab_client, config=None):
        """Initialize project service with GitLab client and configuration.
        
        Sets up the service with caching capabilities and ensures the cache
        directory exists for storing project data between runs.
        
        Args:
            gitlab_client: Authenticated GitLab API client instance
            config: Optional Config object, creates default if None
        """
        self.gl = gitlab_client
        self.config = config or Config()
        self.cached_projects = None  # In-memory cache for performance
        self.cache_file = f".cache/gitlab_group_{self.config.group_id}.json"
        self._ensure_cache_dir()  # Create cache directory if needed
    
    def _sanitize_repo_name(self, name):
        """Sanitize repository name for GitHub compatibility.
        
        GitHub repository names cannot contain spaces, so this method
        replaces spaces with hyphens to create valid repository names.
        
        Args:
            name: Original project name that may contain spaces
            
        Returns:
            str: Sanitized name with spaces replaced by hyphens
        """
        return name.replace(' ', '-')
    
    def _ensure_cache_dir(self):
        """Ensure cache directory exists for storing project cache.
        
        Creates the cache directory if it doesn't exist to ensure
        the cache file can be written without errors.
        """
        cache_dir = os.path.dirname(self.cache_file)
        if not os.path.exists(cache_dir):
            os.makedirs(cache_dir)
    
    def _load_cache(self):
        """Load projects from cache file with backward compatibility.
        
        Attempts to load cached project data from disk. Handles both old
        format (simple array) and new format (object with metadata) for
        backward compatibility. Converts cached dictionaries back to
        project-like objects with attribute access.
        
        Returns:
            list: List of project objects if cache exists and is valid
            None: If cache doesn't exist or is invalid
        """
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'r') as f:
                    cache_data = json.load(f)
                    
                # Handle backward compatibility for cache format changes
                if isinstance(cache_data, list):
                    # Old format: simple array of project data
                    projects_list = cache_data
                    timestamp = "unknown"
                else:
                    # New format: object with metadata and projects array
                    projects_list = cache_data.get('projects', [])
                    timestamp = cache_data.get('timestamp', 'unknown')
                
                # Convert cached dictionaries back to project-like objects
                # Using dynamic type creation to simulate GitLab project objects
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
        """Save projects to cache file with metadata.
        
        Persists project data to disk for faster startup on subsequent runs.
        Stores only essential project information (id, name, full_path) to
        keep the cache file size manageable and avoid storing sensitive data.
        
        Args:
            projects: List of GitLab project objects to cache
        """
        try:
            cache_data = {
                'timestamp': str(os.path.getctime(__file__) if os.path.exists(__file__) else "unknown"),
                'projects': []
            }
            
            # Extract only essential project data for caching
            for project in projects:
                proj_data = {
                    'id': project.id,
                    'name': project.name,
                    'full_path': getattr(project, 'full_path', project.name)
                }
                cache_data['projects'].append(proj_data)
            
            # Write cache file with pretty formatting for debugging
            with open(self.cache_file, 'w') as f:
                json.dump(cache_data, f, indent=2)
            print(f" Saved {len(cache_data['projects'])} projects to cache")
        except Exception as e:
            print(f" Warning: Could not save cache: {e}")
    
    def get_projects(self, force_refresh=False):
        """Get all projects from the GitLab group and its subgroups, with caching.
        
        This method implements a sophisticated caching strategy:
        1. Checks in-memory cache first for fastest response
        2. Tries to load from disk cache if not in memory
        3. Asks user whether to use cache or refresh from API
        4. Fetches fresh data from GitLab API if needed
        5. Recursively traverses all subgroups to find all projects
        
        Args:
            force_refresh: If True, bypasses all caching and fetches fresh data
            
        Returns:
            list: List of GitLab project objects with full_path attributes
        """
        # Fast path: return in-memory cache if available and not forcing refresh
        if not force_refresh and self.cached_projects is not None:
            return self.cached_projects
        
        # Try to load from disk cache (unless forcing refresh)
        if not force_refresh:
            cached = self._load_cache()
            if cached:
                self.cached_projects = cached
                # Interactive cache usage decision
                print(f"\n Found cached data from {len(cached)} projects")
                try:
                    choice = input("Use cached data? (Y/n): ").strip().lower()
                    if choice != 'n':
                        return cached
                    else:
                        print("Rescanning GitLab...")
                except (EOFError, KeyboardInterrupt):
                    # Default to using cache if input fails (non-interactive mode)
                    return cached
        
        # Cache miss or force refresh - fetch fresh data from GitLab API
        try:
            group_id = int(self.config.group_id)
            print(f" Connecting to GitLab group ID: {group_id}")
            
            # Verify authentication before making API calls
            user = self.gl.user
            print(f" Connected as: {user.username}")
            
            # Access the specified group
            group = self.gl.groups.get(group_id)
            print(f" Found group: {group.name}")
            
            # Get all projects from this group and all subgroups recursively
            all_projects = []
            
            def get_projects_from_group(group_obj, path_prefix="", level=0):
                """Recursively fetch projects from a group and all its subgroups.
                
                This nested function implements depth-first traversal of the
                group hierarchy, collecting all projects and building full
                path names for better identification.
                
                Args:
                    group_obj: GitLab group object to process
                    path_prefix: Parent group path for building full paths
                    level: Recursion depth for indentation in output
                """
                indent = "  " * level  # Visual hierarchy in output
                current_path = f"{path_prefix}/{group_obj.name}" if path_prefix else group_obj.name
                
                # Fetch all projects from this group (including archived)
                projects = group_obj.projects.list(all=True)
                print(f"{indent} Found {len(projects)} projects in {current_path}")
                
                # Enhance project objects with full_path for better identification
                for project in projects:
                    project.full_path = f"{current_path}/{project.name}"
                    print(f"{indent}  - {project.name} (ID: {project.id})")
                
                all_projects.extend(projects)
                
                # Recursively process subgroups
                subgroups = group_obj.subgroups.list(all=True)
                print(f"{indent} Found {len(subgroups)} subgroups in {current_path}")
                
                for subgroup in subgroups:
                    try:
                        # Get full subgroup object for detailed processing
                        full_subgroup = self.gl.groups.get(subgroup.id)
                        get_projects_from_group(full_subgroup, current_path, level + 1)
                    except Exception as e:
                        print(f"{indent} Error accessing subgroup {subgroup.name}: {e}")
            
            # Start recursive traversal from the root group
            get_projects_from_group(group)
            print(f"\n Total projects found across all subgroups: {len(all_projects)}")
            
            # Cache the results for future runs
            self._save_cache(all_projects)
            self.cached_projects = all_projects
            
            return all_projects
        except Exception as e:
            # Provide detailed error information for debugging
            print(f" Error fetching GitLab projects: {e}")
            print(f"   Group ID: {self.config.group_id}")
            print(f"   GitLab URL: {self.config.get_gitlab_config()['url']}")
            print(f"   Token starts with: {self.config.gitlab_token[:10]}...")
            
            # Diagnose whether it's an authentication or permissions issue
            try:
                user = self.gl.user
                print(f"   Token works, connected as: {user.username}")
            except Exception as user_e:
                print(f"   Token authentication failed: {user_e}")
            
            return []  # Return empty list to allow graceful degradation
