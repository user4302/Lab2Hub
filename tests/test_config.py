"""Tests for configuration handling."""

import pytest
import os
from gitlab_mirror.config import Config


class TestConfig:
    """Test cases for Config class."""
    
    def test_default_values(self):
        """Test that default values are set correctly."""
        config = Config()
        assert config.github_user == "user4302"
        assert config.group_id == "69289778"
        assert config.registry_file == ".cache/mirror_registry.json"
    
    def test_environment_variables(self, monkeypatch):
        """Test that environment variables are loaded correctly."""
        monkeypatch.setenv("GITHUB_USER", "testuser")
        monkeypatch.setenv("GITLAB_GROUP_ID", "99999")
        
        config = Config()
        assert config.github_user == "testuser"
        assert config.group_id == "99999"
    
    def test_validate_tokens_with_defaults(self):
        """Test token validation with current environment values."""
        config = Config()
        assert config.validate_tokens()  # Environment has real tokens
    
    def test_validate_tokens_with_real_tokens(self, monkeypatch):
        """Test token validation with real token values."""
        monkeypatch.setenv("GITLAB_TOKEN", "real_token_123")
        monkeypatch.setenv("GITHUB_TOKEN", "real_token_456")
        
        config = Config()
        assert config.validate_tokens()
    
    def test_mirror_url_template(self, monkeypatch):
        """Test mirror URL template generation."""
        monkeypatch.setenv("GITHUB_USER", "testuser")
        
        config = Config()
        template = config.mirror_url_template
        assert "testuser" in template
        assert "{token}" in template
        assert "{project}" in template
    
    def test_github_url_template(self, monkeypatch):
        """Test GitHub URL template generation."""
        monkeypatch.setenv("GITHUB_USER", "testuser")
        
        config = Config()
        template = config.github_url_template
        assert "testuser" in template
        assert "{project}" in template
