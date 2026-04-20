# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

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
