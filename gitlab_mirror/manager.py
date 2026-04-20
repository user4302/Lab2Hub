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
        self._init_clients()
    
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
    
    def get_gitlab_projects(self):
        """Get all projects from the GitLab group and its subgroups."""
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
                print(f"Creating GitHub repo: {project_name}...")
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
                    print(f"⚠️ Mirror already exists for {project_name}")
                    return True
            
            # Create new mirror
            gl_project.remote_mirrors.create({
                'url': mirror_url, 
                'enabled': True
            })
            print(f"✅ GitLab Push Mirror enabled for {project_name}")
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
    
    def setup_mirror(self, project_name, project_id):
        """Complete mirror setup workflow for a project."""
        print(f"\n🚀 Setting up mirror for {project_name}...")
        
        # 1. Check if GitHub repo exists, create if not
        repo = self.create_or_get_github_repo(project_name)
        if not repo:
            print(f"❌ Failed to setup mirror for {project_name}: GitHub repo creation failed")
            return False
        
        # 2. Setup GitLab Push Mirror
        if not self.setup_gitlab_mirror(project_name, project_id):
            print(f"❌ Failed to setup mirror for {project_name}: GitLab mirror setup failed")
            return False
        
        # 3. Local Setup for 2-Way (Safe Pulling)
        self.setup_local_remote(project_name)
        
        # 4. Save to Registry
        registry = self.load_registry()
        registry[project_name] = {
            "mirrored": True, 
            "gitlab_id": project_id,
            "github_url": self.config.github_url_template.format(project=project_name),
            "setup_date": str(os.path.getctime(__file__) if os.path.exists(__file__) else "unknown")
        }
        self.save_registry(registry)
        
        print(f"✅ Successfully completed mirror setup for {project_name}")
        return True
    
    def run_cli(self):
        """Main CLI interactive loop."""
        while True:
            try:
                projects = self.get_gitlab_projects()
                if not projects:
                    print("❌ No projects found or failed to fetch projects.")
                    return
                
                registry = self.load_registry()
                
                # Prepare the list for the menu
                options = []
                project_map = {}
                
                for p in projects:
                    status = "[MIRRORED]" if p.name in registry else "[NEW]"
                    # Use full_path if available, otherwise just name
                    display_name = getattr(p, 'full_path', p.name)
                    options.append(f"{status} {display_name}")
                    project_map[f"{status} {display_name}"] = (p.name, p.id)
                
                menu_title = "Select a project to Mirror to GitHub"
                if self.read_only:
                    menu_title = "Select a project to VIEW (Read-Only Mode)"
                
                menu = SelectionMenu(options, menu_title)
                menu.show()
                
                # Check if user pressed Esc or selected nothing (which means exit)
                if menu.selected_option is None or menu.selected_option >= len(options):
                    print(" Goodbye!")
                    break
                
                selected_label = options[menu.selected_option]
                p_name, p_id = project_map[selected_label]
                
                if self.read_only:
                    print(f"\n READ-ONLY: Project '{p_name}' (ID: {p_id})")
                    print(f"   Status: {'Already mirrored' if p_name in registry else 'Not mirrored'}")
                    if p_name in registry:
                        print(f"   GitHub URL: {registry[p_name].get('github_url', 'Unknown')}")
                    print(f"   Would setup mirror to: {self.config.github_url_template.format(project=p_name)}")
                    input("\nPress Enter to return to menu...")
                else:
                    if p_name in registry:
                        confirm = input(f"\n {p_name} is already mirrored. Do you want to re-configure it? (y/N): ")
                        if confirm.lower() != 'y':
                            input("\nPress Enter to return to menu...")
                            continue
                    
                    self.setup_mirror(p_name, p_id)
                    input("\nPress Enter to return to menu...")
                    
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Unexpected error: {e}")
                input("\nPress Enter to continue or Ctrl+C to exit...")
