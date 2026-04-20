"""Tests for registry service."""

import pytest
import json
import os
import tempfile
from gitlab_mirror.registry import Registry
from gitlab_mirror.config import Config


class TestRegistry:
    """Test cases for Registry class."""
    
    def setup_method(self):
        """Setup temporary registry for each test."""
        self.temp_dir = tempfile.mkdtemp()
        self.registry_file = os.path.join(self.temp_dir, "test_registry.json")
        self.config = Config()
        self.config.registry_file = self.registry_file
        self.registry = Registry(self.config)
    
    def teardown_method(self):
        """Cleanup temporary files."""
        if os.path.exists(self.registry_file):
            os.remove(self.registry_file)
        os.rmdir(self.temp_dir)
    
    def test_load_empty_registry(self):
        """Test loading empty registry when file doesn't exist."""
        registry = self.registry.load()
        assert registry == {}
    
    def test_save_and_load_registry(self):
        """Test saving and loading registry data."""
        test_data = {
            "project1": {
                "mirrored": True,
                "github_repo_name": "test-repo",
                "github_url": "https://github.com/user/test-repo.git"
            }
        }
        
        self.registry.save(test_data)
        loaded_data = self.registry.load()
        
        assert loaded_data == test_data
    
    def test_get_mirrored_projects(self):
        """Test getting list of mirrored projects."""
        test_data = {
            "project1": {"mirrored": True},
            "project2": {"mirrored": False},
            "project3": {"mirrored": True}
        }
        self.registry.save(test_data)
        
        mirrored = self.registry.get_mirrored_projects()
        assert set(mirrored) == {"project1", "project2", "project3"}
    
    def test_is_mirrored(self):
        """Test checking if project is mirrored."""
        test_data = {"project1": {"mirrored": True}}
        self.registry.save(test_data)
        
        assert self.registry.is_mirrored("project1") == True
        assert self.registry.is_mirrored("project2") == False
    
    def test_get_project_info(self):
        """Test getting project information."""
        test_data = {
            "project1": {
                "mirrored": True,
                "github_repo_name": "test-repo"
            }
        }
        self.registry.save(test_data)
        
        info = self.registry.get_project_info("project1")
        assert info["github_repo_name"] == "test-repo"
        
        info = self.registry.get_project_info("nonexistent")
        assert info == {}
    
    def test_update_project(self):
        """Test updating project information."""
        project_info = {
            "mirrored": True,
            "github_repo_name": "test-repo"
        }
        
        self.registry.update_project("project1", project_info)
        loaded_data = self.registry.load()
        
        assert loaded_data["project1"] == project_info
    
    def test_remove_project(self):
        """Test removing project from registry."""
        test_data = {
            "project1": {"mirrored": True},
            "project2": {"mirrored": True}
        }
        self.registry.save(test_data)
        
        result = self.registry.remove_project("project1")
        assert result == True
        
        loaded_data = self.registry.load()
        assert "project1" not in loaded_data
        assert "project2" in loaded_data
        
        result = self.registry.remove_project("nonexistent")
        assert result == False
    
    def test_clear_registry(self):
        """Test clearing the entire registry."""
        test_data = {"project1": {"mirrored": True}}
        self.registry.save(test_data)
        
        self.registry.clear_registry()
        loaded_data = self.registry.load()
        
        assert loaded_data == {}
    
    def test_get_registry_stats(self):
        """Test getting registry statistics."""
        test_data = {
            "project1": {"mirrored": True},
            "project2": {"mirrored": False},
            "project3": {"mirrored": True}
        }
        self.registry.save(test_data)
        
        stats = self.registry.get_registry_stats()
        
        assert stats["total_projects"] == 3
        assert stats["mirrored_projects"] == 2
        assert stats["registry_file"] == self.registry_file
    
    def test_handle_corrupted_registry(self):
        """Test handling corrupted registry file."""
        # Write invalid JSON to file
        with open(self.registry_file, 'w') as f:
            f.write("invalid json content")
        
        # Should return empty dict and not crash
        registry = self.registry.load()
        assert registry == {}
