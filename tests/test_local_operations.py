"""Tests for local operations service."""

import pytest
import os
import tempfile
from unittest.mock import patch, MagicMock
from gitlab_mirror.local_operations import LocalOperations
from gitlab_mirror.config import Config


class TestLocalOperations:
    """Test cases for LocalOperations class."""
    
    def setup_method(self):
        """Setup for each test."""
        self.config = Config()
        self.local_ops = LocalOperations(self.config)
    
    def test_is_git_repository_true(self):
        """Test detecting git repository when .git exists."""
        with patch('os.path.exists', return_value=True):
            assert self.local_ops.is_git_repository() == True
    
    def test_is_git_repository_false(self):
        """Test detecting non-git repository when .git doesn't exist."""
        with patch('os.path.exists', return_value=False):
            assert self.local_ops.is_git_repository() == False
    
    def test_get_remotes_git_repo(self):
        """Test getting remotes from git repository."""
        with patch('os.path.exists', return_value=True):
            with patch('os.popen') as mock_popen:
                mock_process = MagicMock()
                mock_process.read.return_value = "origin\nupstream\n"
                mock_popen.return_value = mock_process
                
                remotes = self.local_ops.get_remotes()
                assert remotes == ["origin", "upstream"]
    
    def test_get_remotes_no_git_repo(self):
        """Test getting remotes from non-git repository."""
        with patch('os.path.exists', return_value=False):
            remotes = self.local_ops.get_remotes()
            assert remotes == []
    
    def test_get_remotes_empty(self):
        """Test getting remotes when none exist."""
        with patch('os.path.exists', return_value=True):
            with patch('os.popen') as mock_popen:
                mock_process = MagicMock()
                mock_process.read.return_value = ""
                mock_popen.return_value = mock_process
                
                remotes = self.local_ops.get_remotes()
                assert remotes == []
    
    def test_get_remote_url_success(self):
        """Test getting remote URL successfully."""
        with patch('os.path.exists', return_value=True):
            with patch('os.popen') as mock_popen:
                mock_process = MagicMock()
                mock_process.read.return_value = "https://github.com/user/repo.git"
                mock_popen.return_value = mock_process
                
                url = self.local_ops.get_remote_url("origin")
                assert url == "https://github.com/user/repo.git"
    
    def test_get_remote_url_no_git_repo(self):
        """Test getting remote URL from non-git repository."""
        with patch('os.path.exists', return_value=False):
            url = self.local_ops.get_remote_url("origin")
            assert url is None
    
    def test_get_remote_url_not_exist(self):
        """Test getting URL for non-existent remote."""
        with patch('os.path.exists', return_value=True):
            with patch('os.popen') as mock_popen:
                mock_process = MagicMock()
                mock_process.read.return_value = ""
                mock_popen.return_value = mock_process
                
                url = self.local_ops.get_remote_url("nonexistent")
                assert url is None
    
    def test_remote_exists_true(self):
        """Test checking if remote exists when it does."""
        with patch.object(self.local_ops, 'get_remotes', return_value=['origin', 'upstream']):
            assert self.local_ops.remote_exists('origin') == True
            assert self.local_ops.remote_exists('upstream') == True
    
    def test_remote_exists_false(self):
        """Test checking if remote exists when it doesn't."""
        with patch.object(self.local_ops, 'get_remotes', return_value=['origin']):
            assert self.local_ops.remote_exists('nonexistent') == False
    
    def test_add_remote_success(self):
        """Test adding new remote successfully."""
        with patch.object(self.local_ops, 'is_git_repository', return_value=True):
            with patch.object(self.local_ops, 'remote_exists', return_value=False):
                with patch('os.system') as mock_system:
                    self.local_ops.add_remote('github', 'https://github.com/user/repo.git')
                    mock_system.assert_called_once_with('git remote add github https://github.com/user/repo.git')
    
    def test_add_remote_already_exists(self):
        """Test adding remote that already exists."""
        with patch.object(self.local_ops, 'is_git_repository', return_value=True):
            with patch.object(self.local_ops, 'remote_exists', return_value=True):
                with patch('os.system') as mock_system:
                    result = self.local_ops.add_remote('github', 'https://github.com/user/repo.git')
                    assert result == False
                    mock_system.assert_not_called()
    
    def test_add_remote_no_git_repo(self):
        """Test adding remote in non-git repository."""
        with patch.object(self.local_ops, 'is_git_repository', return_value=False):
            with patch('os.system') as mock_system:
                result = self.local_ops.add_remote('github', 'https://github.com/user/repo.git')
                assert result == False
                mock_system.assert_not_called()
    
    def test_remove_remote_success(self):
        """Test removing remote successfully."""
        with patch.object(self.local_ops, 'is_git_repository', return_value=True):
            with patch.object(self.local_ops, 'remote_exists', return_value=True):
                with patch('os.system') as mock_system:
                    self.local_ops.remove_remote('github')
                    mock_system.assert_called_once_with('git remote remove github')
    
    def test_remove_remote_not_exist(self):
        """Test removing remote that doesn't exist."""
        with patch.object(self.local_ops, 'is_git_repository', return_value=True):
            with patch.object(self.local_ops, 'remote_exists', return_value=False):
                with patch('os.system') as mock_system:
                    result = self.local_ops.remove_remote('nonexistent')
                    assert result == False
                    mock_system.assert_not_called()
    
    def test_remove_remote_no_git_repo(self):
        """Test removing remote in non-git repository."""
        with patch.object(self.local_ops, 'is_git_repository', return_value=False):
            with patch('os.system') as mock_system:
                result = self.local_ops.remove_remote('github')
                assert result == False
                mock_system.assert_not_called()
    
    def test_setup_github_remote_already_exists(self):
        """Test setting up GitHub remote when it already exists."""
        with patch.object(self.local_ops, 'is_git_repository', return_value=True):
            with patch('os.popen') as mock_popen:
                mock_process = MagicMock()
                mock_process.read.return_value = "https://github.com/user/repo.git"
                mock_popen.return_value = mock_process
                
                result = self.local_ops.setup_github_remote('test-repo')
                assert result == True
    
    def test_setup_github_remote_new(self):
        """Test setting up new GitHub remote."""
        with patch.object(self.local_ops, 'is_git_repository', return_value=True):
            with patch('os.popen') as mock_popen:
                mock_process = MagicMock()
                mock_process.read.return_value = ""  # Remote doesn't exist
                mock_popen.return_value = mock_process
                
                with patch('os.system') as mock_system:
                    with patch.object(self.config, 'github_user', 'testuser'):
                        result = self.local_ops.setup_github_remote('test-repo')
                        assert result == True
                        mock_system.assert_called_once_with('git remote add github https://github.com/testuser/test-repo.git')
    
    def test_setup_github_remote_no_git_repo(self):
        """Test setting up GitHub remote in non-git repository."""
        with patch('os.path.exists', return_value=False):
            result = self.local_ops.setup_github_remote('test-repo')
            assert result == False
