# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.6.2]

### Changed
- Enhanced console output with descriptive emoji indicators throughout MirrorService
- Improved visual hierarchy and user feedback readability with consistent emoji usage
- Added contextual emojis for different message types (success, error, info, warnings)

## [1.6.1]

### Added
- `--help`/`-h` CLI flag to display comprehensive help information
- Comprehensive help text with usage examples and environment variable documentation
- Interactive help display with clear formatting and examples

### Fixed
- Import path in `__init__.py` to use correct `.core` module instead of `.manager`

## [1.6.0]

### Added
- `--setup-local-remote` CLI command for manual GitHub remote setup to current repository
- Interactive mode for selecting mirrored projects and adding GitHub remotes

### Changed
- Renamed `MirrorManager` class to `Lab2Hub` throughout codebase for better naming consistency
- Disabled automatic local remote setup in mirror setup workflow for manual control
- Updated imports and exports to reflect class name changes

## [1.5.1]
- Updated all repository URLs across documentation files
- Added comprehensive uv installation and development instructions
- Updated CLI command examples to use uv run lab2hub
- Added uv tool configuration with Windows-compatible link mode

## [1.5.0]

### Changed
- Renamed project from gitlab-mirror-to-github to lab2hub for better memorability
- Updated CLI command from mirror-manager to lab2hub
- Renamed main package directory from gitlab_mirror/ to lab2hub/
- Updated all import statements and documentation references
- Updated package name and configuration in pyproject.toml

## [1.4.1]

### Added
- Comprehensive code documentation across all gitlab_mirror package files
- Detailed class-level docstrings explaining purpose, attributes, and architecture
- Enhanced method docstrings with proper Args/Returns documentation following PEP 257
- Inline comments explaining complex logic, error handling, and design decisions
- Package initialization documentation with usage examples and public API exports
- Comprehensive documentation with README.md, CONTRIBUTING.md, and SECURITY.md
- Professional badges and shields for project metadata
- Detailed installation and usage instructions
- Development guidelines and code style documentation

### Changed
- Improved code maintainability with thorough documentation coverage
- Enhanced developer experience with clear API documentation
- Documented CLI patterns, API integration, caching logic, and retry mechanisms
- Updated project documentation for better user experience
- Enhanced README with complete feature descriptions and examples

## [1.4.0]

### Changed
- Modularized manager.py from 659 to 359 lines using dependency injection pattern
- Extracted 6 focused service classes for better maintainability and testability
- Enhanced code organization following Single Responsibility Principle
- Added comprehensive unit test coverage with 29 new tests (100% pass rate)
- Improved CLI output with emojis for better visual feedback and user experience
- Added contextual emojis to different operation types (sync, success, error, info, warnings)
- Fixed character encoding issues in sync mode output messages

### Added
- client_manager.py for API client initialization and connection management
- project_service.py for GitLab project fetching and caching operations
- github_service.py for GitHub repository creation and management
- mirror_service.py for core mirroring logic and synchronization
- registry.py for mirror registry persistence with JSON storage
- local_operations.py for local git repository remote management
- Comprehensive test suite with test_registry.py and test_local_operations.py

## [1.3.0]

### Added
- Automatic mirror sync functionality using GitLab's mirror.sync() API endpoint
- New `--sync`/`-s` CLI flag for manual sync of existing mirrors
- Robust URL matching logic to handle repository name differences (spaces vs hyphens)
- Retry mechanism with 3 attempts and 2-second delays for sync reliability
- Enhanced user feedback and error reporting throughout sync operations
- pytest dependency added to project requirements

### Changed
- Updated mirror setup process to automatically trigger sync after creation
- Modified test configuration to match actual environment values
- Enhanced CLI documentation with sync mode usage instructions
- Improved error handling and status messages in mirror operations

## [1.2.0]

### Added
- Automatic repository name sanitization by replacing spaces with hyphens
- Pre-sanitized default names displayed to users to prevent mirroring issues
- Users can still override default names manually when needed

## [1.1.0]

### Added
- Multiple project selection support with comma-separated input (e.g., "1,2,3" or "1-3")
- Custom numbered list display replacing SelectionMenu dependency
- Batch processing confirmation for multiple selected projects
- Enhanced error handling for invalid user selections
- Improved read-only mode to handle multiple projects simultaneously

### Changed
- Replaced consolemenu SelectionMenu with custom input parsing
- Updated CLI interface to support batch operations
- Improved user experience with clearer selection prompts

## [1.0.0] - 2025-04-21

### Added
- Initial GitLab to GitHub mirroring CLI tool
- Core package structure with CLI, config, and manager modules
- Interactive project selection and mirror setup
- JSON-based registry for tracking mirrored projects
- Support for read-only mode and environment variable configuration
- Comprehensive error handling and user feedback
