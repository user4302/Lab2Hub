# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed
- Enhanced CLI output with emojis for better visual feedback and user experience
- Added contextual emojis to different operation types (sync, success, error, info, warnings)
- Fixed character encoding issues in sync mode output messages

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
