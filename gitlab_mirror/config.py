"""Configuration handling for GitLab to GitHub Mirror Manager."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Configuration class for managing environment variables and settings."""
    
    def __init__(self):
        """Initialize configuration with environment variables and defaults."""
        self.gitlab_token = os.getenv('GITLAB_TOKEN', "your_gitlab_personal_token")
        self.github_token = os.getenv('GITHUB_TOKEN', "your_github_personal_token")
        self.github_user = os.getenv('GITHUB_USER', "user4302")
        self.group_id = os.getenv('GITLAB_GROUP_ID', "12345678")
        self.registry_file = ".cache/mirror_registry.json"
    
    def validate_tokens(self):
        """Validate that tokens are not using default placeholder values."""
        return (self.gitlab_token != "your_gitlab_personal_token" and 
                self.github_token != "your_github_personal_token")
    
    def get_gitlab_config(self):
        """Get GitLab configuration for API client."""
        return {
            'url': 'https://gitlab.com',
            'private_token': self.gitlab_token
        }
    
    def get_github_config(self):
        """Get GitHub configuration for API client."""
        return {
            'token': self.github_token,
            'username': self.github_user
        }
    
    def show_env_help(self):
        """Display help message for environment variables."""
        print("Please set environment variables:")
        print("  GITLAB_TOKEN")
        print("  GITHUB_TOKEN")
        print("  GITHUB_USER (optional, defaults to user4302)")
        print("  GITLAB_GROUP_ID (optional, defaults to 12345678)")
    
    @property
    def mirror_url_template(self):
        """Template for creating mirror URLs."""
        return f"https://{self.github_user}:{{token}}@github.com/{self.github_user}/{{project}}.git"
    
    @property
    def github_url_template(self):
        """Template for GitHub repository URLs."""
        return f"https://github.com/{self.github_user}/{{project}}.git"
