"""Local remote CLI module for interactive GitHub remote setup."""

import os
from .local_operations import LocalOperations


class LocalRemoteCLI:
    """Handles interactive CLI for setting up local GitHub remotes.
    
    This class provides a dedicated interface for users to add GitHub remotes
    to their local repositories for 2-way synchronization with mirrored projects.
    It separates the CLI logic from the core mirroring functionality.
    
    Attributes:
        local_operations: LocalOperations instance for git repository management
    """
    
    def __init__(self, local_operations):
        """Initialize the local remote CLI.
        
        Args:
            local_operations: LocalOperations instance for git operations
        """
        self.local_operations = local_operations
    
    def run_setup_local_remote_mode(self, registry):
        """Run interactive mode for setting up local GitHub remotes.
        
        This mode allows users to select a mirrored project and add its
        GitHub remote to the current local repository for 2-way synchronization.
        
        Args:
            registry: Dictionary of mirrored projects from the registry
        """
        print("\n" + "=" * 50)
        print("SETUP LOCAL REMOTE MODE")
        print("=" * 50)
        print("This mode allows you to add a GitHub remote to your current")
        print("local repository for pulling from GitHub mirrors.\n")
        
        # Check if current directory is a git repository
        if not self.local_operations.is_git_repository():
            print(" Error: Current directory is not a git repository.")
            print(" Please run this command from within a git repository.")
            return
        
        # Show current repository info
        current_repo = os.path.basename(os.getcwd())
        print(f" Current repository: {current_repo}")
        
        # Get existing remotes
        existing_remotes = self.local_operations.get_remotes()
        if existing_remotes:
            print(f" Existing remotes: {', '.join(existing_remotes)}")
        else:
            print(" No existing remotes found.")
        
        # Validate registry
        if not registry:
            print(" No mirrored projects found. You need to set up mirrors first.")
            return
        
        print(f"\n Available mirrored projects:")
        print("=" * 50)
        
        # Create numbered list of mirrored projects
        options = []
        project_map = {}
        
        for project_name, project_info in registry.items():
            github_url = project_info.get('github_url', 'Unknown')
            option_text = f"{project_name}"
            options.append(option_text)
            project_map[option_text] = project_name
            print(f"{len(options):2d}. {option_text} -> {github_url}")
        
        print(f"\nSelect a project to add as GitHub remote to '{current_repo}':")
        print("Enter selection (number), or press Enter to exit:")
        
        user_input = input("> ").strip()
        
        if not user_input:
            print(" Goodbye!")
            return
        
        try:
            selection_index = int(user_input) - 1
            if 0 <= selection_index < len(options):
                selected_project = options[selection_index]
                project_name = project_map[selected_project]
                
                # Get project info
                project_info = registry[project_name]
                github_url = project_info.get('github_url', 'Unknown')
                
                print(f"\n Selected project: {project_name}")
                print(f" GitHub URL: {github_url}")
                print(f" Target repository: {current_repo}")
                
                confirm = input(f"\n Add '{project_name}' GitHub remote to '{current_repo}'? (y/N): ").strip().lower()
                if confirm == 'y':
                    success = self._setup_local_remote(project_name)
                    if success:
                        print(f" Successfully added 'github' remote for {project_name}")
                        print(f" You can now pull from GitHub: git pull github main")
                    else:
                        print(f" Failed to add remote for {project_name}")
                else:
                    print(" Operation cancelled.")
            else:
                print(" Invalid selection.")
        except ValueError:
            print(" Invalid input. Please enter a number.")
        except Exception as e:
            print(f" Error: {e}")
    
    def _setup_local_remote(self, project_name):
        """Setup GitHub remote for the specified project.
        
        Args:
            project_name: Name of the project to add remote for
            
        Returns:
            bool: True if remote was added successfully, False otherwise
        """
        return self.local_operations.setup_github_remote(project_name)
