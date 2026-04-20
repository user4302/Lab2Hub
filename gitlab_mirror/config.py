"""Configuration handling for GitLab to GitHub Mirror Manager."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file at module import time
# This ensures all environment variables are available when Config is instantiated
load_dotenv()


class Config:
    """Configuration class for managing environment variables and settings.
    
    This class handles all configuration for the GitLab to GitHub mirror manager,
    including API tokens, user settings, and file paths. It uses environment
    variables with sensible defaults and provides validation methods.
    
    Environment Variables:
        GITLAB_TOKEN: GitLab Personal Access Token (required)
        GITHUB_TOKEN: GitHub Personal Access Token (required)
        GITHUB_USER: GitHub username (optional, defaults to user4302)
        GITLAB_GROUP_ID: GitLab group ID (optional, defaults to 12345678)
    
    Attributes:
        gitlab_token: GitLab API token for authentication
        github_token: GitHub API token for authentication
        github_user: GitHub username for repository operations
        group_id: GitLab group ID for project discovery
        registry_file: Path to JSON registry file for state persistence
    """
    
    def __init__(self):
        """Initialize configuration with environment variables and defaults.
        
        Loads configuration from environment variables, using placeholder values
        for missing required variables. This allows the application to start
        and provide helpful error messages when tokens are missing.
        """
        # Required tokens - use placeholder values for validation detection
        self.gitlab_token = os.getenv('GITLAB_TOKEN', "your_gitlab_personal_token")
        self.github_token = os.getenv('GITHUB_TOKEN', "your_github_personal_token")
        
        # Optional settings with sensible defaults
        self.github_user = os.getenv('GITHUB_USER', "user4302")
        self.group_id = os.getenv('GITLAB_GROUP_ID', "12345678")
        
        # File path for persistent mirror registry
        self.registry_file = ".cache/mirror_registry.json"
    
    def validate_tokens(self):
        """Validate that tokens are not using default placeholder values.
        
        This method checks if the required API tokens have been properly set
        in the environment variables. It detects the placeholder values used
        when tokens are missing.
        
        Returns:
            bool: True if both tokens are properly set, False otherwise
        """
        return (self.gitlab_token != "your_gitlab_personal_token" and 
                self.github_token != "your_github_personal_token")
    
    def get_gitlab_config(self):
        """Get GitLab configuration for API client initialization.
        
        Returns a dictionary with the required configuration for the
        python-gitlab library to connect to GitLab's API.
        
        Returns:
            dict: GitLab API configuration with URL and authentication token
        """
        return {
            'url': 'https://gitlab.com',  # GitLab.com API endpoint
            'private_token': self.gitlab_token  # Authentication token
        }
    
    def get_github_config(self):
        """Get GitHub configuration for API client initialization.
        
        Returns a dictionary with the required configuration for the
        PyGithub library to connect to GitHub's API.
        
        Returns:
            dict: GitHub API configuration with token and username
        """
        return {
            'token': self.github_token,  # GitHub personal access token
            'username': self.github_user  # GitHub username for operations
        }
    
    def show_env_help(self):
        """Display help message for environment variables.
        
        Shows users which environment variables need to be set and provides
        guidance on optional variables and their defaults.
        """
        print("Please set environment variables:")
        print("  GITLAB_TOKEN")
        print("  GITHUB_TOKEN")
        print("  GITHUB_USER (optional, defaults to user4302)")
        print("  GITLAB_GROUP_ID (optional, defaults to 12345678)")
    
    @property
    def mirror_url_template(self):
        """Template for creating GitLab mirror URLs with authentication.
        
        This template is used to create authenticated Git URLs that GitLab
        can use to push repositories to GitHub. The token placeholder
        is replaced with the actual GitHub token when used.
        
        Returns:
            str: URL template with placeholders for token and project name
        """
        return f"https://{self.github_user}:{{token}}@github.com/{self.github_user}/{{project}}.git"
    
    @property
    def github_url_template(self):
        """Template for GitHub repository URLs (public-facing).
        
        This template is used to create the public GitHub URLs that are
        displayed to users and stored in the registry. Unlike the mirror
        URL template, this doesn't include authentication.
        
        Returns:
            str: URL template with placeholder for project name
        """
        return f"https://github.com/{self.github_user}/{{project}}.git"
