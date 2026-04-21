"""Lab2Hub class for handling GitLab to GitHub mirroring operations."""

import sys
from pathlib import Path

from .config import Config
from .client_manager import ClientManager
from .project_service import ProjectService
from .github_service import GitHubService
from .mirror_service import MirrorService
from .registry import Registry
from .local_operations import LocalOperations
from .local_remote_cli import LocalRemoteCLI


class Lab2Hub:
    """Main class for managing GitLab to GitHub mirrors.
    
    This class orchestrates the entire mirroring workflow by coordinating
    multiple services. It provides both interactive CLI interfaces and
    programmatic APIs for setting up and managing repository mirrors.
    
    Attributes:
        config: Configuration object containing tokens and settings
        read_only: If True, operations will be previewed without execution
        client_manager: Handles API client initialization and connections
        project_service: Manages GitLab project discovery and caching
        github_service: Handles GitHub repository operations
        registry: Persists mirror state in JSON format
        mirror_service: Core mirroring logic and synchronization
        local_operations: Manages local git repository operations
    """
    
    def __init__(self, config=None, read_only=False):
        """Initialize the Lab2Hub with configuration and services.
        
        Uses dependency injection to create all required service instances.
        This architecture allows for easier testing and modularity.
        
        Args:
            config: Optional Config object, creates default if None
            read_only: If True, only preview operations without making changes
        """
        self.config = config or Config()
        self.read_only = read_only
        
        # Initialize services using dependency injection pattern
        # This ensures loose coupling and makes testing easier
        self.client_manager = ClientManager(self.config)
        self.project_service = ProjectService(
            self.client_manager.get_gitlab_client(), 
            self.config
        )
        self.github_service = GitHubService(
            self.client_manager.get_github_client(),
            self.client_manager.get_github_user(),
            self.config
        )
        self.registry = Registry(self.config)
        self.mirror_service = MirrorService(
            self.client_manager.get_gitlab_client(),
            self.config,
            self.registry
        )
        self.local_operations = LocalOperations(self.config)
        self.local_remote_cli = LocalRemoteCLI(self.local_operations)
    
    def _sanitize_repo_name(self, name):
        """Sanitize repository name for GitHub compatibility.
        
        GitHub doesn't allow spaces in repository names, so we replace them
        with hyphens. This delegation allows the service to handle the
        actual sanitization logic.
        
        Args:
            name: Original project name that may contain spaces
            
        Returns:
            Sanitized name with spaces replaced by hyphens
        """
        return self.project_service._sanitize_repo_name(name)
    
    def load_registry(self):
        """Load the mirror registry from JSON file."""
        return self.registry.load()
    
    def save_registry(self, data):
        """Save the mirror registry to JSON file."""
        self.registry.save(data)
    
    def get_gitlab_projects(self, force_refresh=False):
        """Get all projects from the GitLab group and its subgroups, with caching."""
        return self.project_service.get_projects(force_refresh)
    
    def create_or_get_github_repo(self, project_name):
        """Create GitHub repo if it doesn't exist, or return existing one."""
        return self.github_service.create_or_get_repo(project_name)
    
    def trigger_mirror_sync(self, project_name, project_id, max_retries=3):
        """Trigger an immediate sync of the GitLab push mirror."""
        return self.mirror_service.trigger_mirror_sync(project_name, project_id, max_retries)
    
    def setup_gitlab_mirror(self, project_name, project_id):
        """Setup GitLab push mirror for the project."""
        return self.mirror_service.setup_gitlab_mirror(project_name, project_id)
    
        
    def setup_local_remote(self, project_name):
        """Add GitHub remote to local git repository if in a git directory."""
        return self.local_operations.setup_github_remote(project_name)
    
    def run_setup_local_remote_mode(self):
        """Run interactive mode for setting up local GitHub remotes.
        
        This mode allows users to select a mirrored project and add its
        GitHub remote to the current local repository for 2-way synchronization.
        """
        registry = self.load_registry()
        self.local_remote_cli.run_setup_local_remote_mode(registry)
    
    def setup_mirror(self, project_name, project_id, github_repo_name=None):
        """Complete mirror setup workflow for a project.
        
        This method orchestrates the full mirror creation process:
        1. Creates GitHub repository if it doesn't exist
        2. Sets up GitLab push mirror to GitHub
        3. Configures local git remote for 2-way sync
        4. Registers the mirror in the persistent registry
        
        Args:
            project_name: Original GitLab project name
            project_id: GitLab project ID for API calls
            github_repo_name: Optional custom GitHub repo name
            
        Returns:
            True if mirror setup succeeded, False otherwise
        """
        github_repo_name = github_repo_name or project_name
        
        # Step 1: Ensure GitHub repository exists, create if needed
        repo = self.create_or_get_github_repo(github_repo_name)
        if not repo:
            print(f" Failed to setup mirror for {project_name}: GitHub repo creation failed")
            return False
        
        # Step 2: Configure GitLab to push to GitHub repository
        if not self.setup_gitlab_mirror(github_repo_name, project_id):
            print(f" Failed to setup mirror for {project_name}: GitLab mirror setup failed")
            return False
        
        # Step 3: Add GitHub remote to local repo for 2-way synchronization
        # DISABLED: Local remote setup should be manual via setup-local-remote command
        # This enables safe pulling from GitHub while maintaining GitLab as primary
        # self.setup_local_remote(github_repo_name)
        
        # Step 4: Complete the setup and register the mirror
        return self.mirror_service.setup_complete_mirror(
            project_name, project_id, github_repo_name, self.github_service
        )
    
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
                    print(f"\n Syncing {p_name}...")
                    success = self.trigger_mirror_sync(p_name, p_id)
                    if success:
                        print(f" Sync triggered successfully for {p_name}")
                    else:
                        print(f" Sync failed for {p_name}")
                
                input("\nPress Enter to continue...")
                
            except KeyboardInterrupt:
                print("\n Goodbye!")
                break
            except Exception as e:
                print(f" Unexpected error: {e}")
                input("\nPress Enter to continue or Ctrl+C to exit...")
    
    def _parse_multiple_selections(self, user_input, max_options):
        """Parse comma-separated or range-based user selections.
        
        Supports flexible input formats:
        - Individual numbers: "1, 3, 5"
        - Ranges: "1-4" (inclusive)
        - Mixed: "1, 3-5, 7"
        
        Args:
            user_input: Raw string input from user
            max_options: Maximum valid option number for bounds checking
            
        Returns:
            List of 0-based indices for selected options
            Empty list if input is invalid or empty
        """
        try:
            # Handle empty input - user wants to exit
            if not user_input.strip():
                return []
            
            # Parse comma-separated parts (ranges and individual numbers)
            indexes = []
            parts = user_input.split(',')
            
            for part in parts:
                part = part.strip()
                if '-' in part:
                    # Handle range syntax like "1-4"
                    start, end = map(int, part.split('-'))
                    # Clamp to valid range to prevent out-of-bounds errors
                    start = max(1, start)  # 1-based indexing
                    end = min(max_options, end)  # Respect max options
                    indexes.extend(range(start, end + 1))
                else:
                    # Handle individual number selection
                    num = int(part)
                    if 1 <= num <= max_options:
                        indexes.append(num)
            
            # Convert to 0-based indices for internal use and remove duplicates
            return sorted(set([i - 1 for i in indexes]))
        except (ValueError, IndexError):
            # Return empty list on any parsing error - user will be prompted again
            return []
    
    def run_cli(self, force_refresh=False):
        """Main CLI interactive loop for project selection and mirroring.
        
        Provides an interactive menu where users can:
        - View all available GitLab projects
        - Select multiple projects for mirroring
        - Choose custom GitHub repository names
        - Preview operations in read-only mode
        
        Args:
            force_refresh: If True, bypasses project cache and fetches fresh data
        """
        while True:
            try:
                # Fetch projects from GitLab (with optional cache refresh)
                projects = self.get_gitlab_projects(force_refresh=force_refresh)
                # Only refresh on first iteration to avoid repeated API calls
                force_refresh = False
                
                if not projects:
                    print("❌ No projects found or failed to fetch projects.")
                    return
                
                # Load existing mirror registry to show status
                registry = self.load_registry()
                
                # Build interactive menu options with status indicators
                options = []
                project_map = {}
                
                # Create numbered list of projects with mirror status
                for p in projects:
                    # Show mirror status to help users identify already mirrored projects
                    status = "[MIRRORED]" if p.name in registry else "[NEW]"
                    # Use full_path for better project identification in groups
                    display_name = getattr(p, 'full_path', p.name)
                    option_text = f"{status} {display_name}"
                    options.append(option_text)
                    project_map[option_text] = (p.name, p.id)
                
                # Dynamic menu title based on operation mode
                menu_title = "Select projects to Mirror to GitHub (enter numbers separated by commas, e.g. 1,2,3 or 1-3)"
                if self.read_only:
                    menu_title = "Select projects to VIEW (Read-Only Mode) (enter numbers separated by commas)"
                
                # Display formatted menu with numbered options
                print(f"\n{menu_title}")
                print("=" * len(menu_title))
                for i, option in enumerate(options, 1):
                    print(f"{i:2d}. {option}")
                print("\nEnter selection (comma-separated, e.g. 1,2,3 or 1-3), or press Enter to exit:")
                
                user_input = input("> ").strip()
                
                # Empty input signals user wants to exit
                if not user_input:
                    print(" Goodbye!")
                    break
                
                # Parse flexible selection format (commas, ranges, etc.)
                selected_indices = self._parse_multiple_selections(user_input, len(options))
                
                # Validate selection and provide feedback
                if not selected_indices:
                    print(" Invalid selection. Please try again.")
                    input("Press Enter to continue...")
                    continue
                
                # Convert selected indices back to project tuples
                selected_projects = []
                for option_index in selected_indices:
                    selected_label = options[option_index]
                    p_name, p_id = project_map[selected_label]
                    selected_projects.append((p_name, p_id))
                
                # Show selection summary for confirmation
                print(f"\n Selected {len(selected_projects)} project(s):")
                for p_name, p_id in selected_projects:
                    print(f"  - {p_name} (ID: {p_id})")
                
                if self.read_only:
                    # Read-only mode: Preview operations without making changes
                    for p_name, p_id in selected_projects:
                        print(f"\n READ-ONLY: Project '{p_name}' (ID: {p_id})")
                        print(f"   Status: {'Already mirrored' if p_name in registry else 'Not mirrored'}")
                        if p_name in registry:
                            print(f"   GitHub URL: {registry[p_name].get('github_url', 'Unknown')}")
                        
                        # Show default sanitized name and allow customization
                        default_name = self._sanitize_repo_name(p_name)
                        custom_name = input(f"   GitHub repo name [{default_name}]: ").strip()
                        final_name = custom_name if custom_name else default_name
                        
                        # Preview what would be created
                        print(f"   Would setup mirror to: {self.config.github_url_template.format(project=final_name)}")
                        if custom_name:
                            print(f"   Note: Repository will be renamed from '{p_name}' to '{final_name}'")
                    
                    input("\nPress Enter to return to menu...")
                else:
                    # Production mode: Actually perform the mirroring operations
                    confirm = input(f"\n Process all {len(selected_projects)} selected projects? (Y/n): ").strip().lower()
                    if confirm == 'n':
                        input("\nPress Enter to return to menu...")
                        continue
                    
                    # Process each selected project individually
                    for p_name, p_id in selected_projects:
                        # Check if project is already mirrored and get confirmation
                        if p_name in registry:
                            reconfirm = input(f"\n {p_name} is already mirrored. Do you want to re-configure it? (y/N): ")
                            if reconfirm.lower() != 'y':
                                print(f"   Skipping {p_name}")
                                continue
                        
                        # Get GitHub repository name (allow customization)
                        default_name = self._sanitize_repo_name(p_name)
                        custom_name = input(f"\n GitHub repo name for '{p_name}' [{default_name}]: ").strip()
                        github_repo_name = custom_name if custom_name else default_name
                        
                        # Warn about renaming if custom name is provided
                        if custom_name:
                            print(f"   Repository will be renamed from '{p_name}' to '{github_repo_name}'")
                        
                        # Execute the mirror setup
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
