# GitLab to GitHub Mirror Manager

A Python CLI tool for managing GitLab to GitHub repository mirroring with 2-way synchronization support. 

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.8+-green.svg)
![Version](https://img.shields.io/badge/version-1.4.1-orange.svg)

## Features 

- **Interactive CLI**: User-friendly command-line interface for managing mirrors
- **2-Way Sync**: Supports GitLab-to-Github mirroring with local synchronization
- **Batch Operations**: Select and process multiple projects at once
- **Read-Only Mode**: Preview operations without making changes
- **Registry Management**: JSON-based state persistence for mirror tracking
- **Error Handling**: Robust error handling with retry mechanisms
- **Local Git Integration**: Automatic setup of GitHub remotes in local repos

## Tech Stack / Built With 

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![GitLab API](https://img.shields.io/badge/python--gitlab-4.0.0+-orange.svg)
![GitHub API](https://img.shields.io/badge/PyGithub-2.0.0+-black.svg)
![Console Menu](https://img.shields.io/badge/console--menu-0.8.0+-purple.svg)

- **Python 3.8+** - Core runtime
- **python-gitlab** - GitLab API client
- **PyGithub** - GitHub API client  
- **console-menu** - Interactive CLI menus
- **python-dotenv** - Environment variable management

## Prerequisites

- Python 3.8 or higher
- Git installed and configured
- GitLab account with appropriate permissions
- GitHub account with repository creation permissions
- GitLab Personal Access Token with `api` scope
- GitHub Personal Access Token with `repo` scope

## Installation 

1. **Clone the repository:**
   ```bash
   git clone https://gitlab.com/user4302_Projects/coding/python/gitlab-mirror-to-github.git
   cd gitlab-mirror-to-github
   ```

2. **Install dependencies:**
   ```bash
   pip install -e .
   ```

   Or with development dependencies:
   ```bash
   pip install -e ".[dev]"
   ```

3. **Set up environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env with your tokens
   ```

## Usage / Quick Start 

1. **Configure your tokens** in `.env`:
   ```
   GITLAB_TOKEN=your_gitlab_token_here
   GITHUB_TOKEN=your_github_token_here
   GITLAB_URL=https://gitlab.com
   GITHUB_URL=https://github.com
   ```

2. **Run the CLI:**
   ```bash
   mirror-manager
   ```

3. **Available modes:**
   ```bash
   # Interactive mirror setup (default)
   mirror-manager

   # Read-only mode - preview without changes
   mirror-manager --read-only

   # Sync existing mirrors
   mirror-manager --sync

   # Force refresh GitLab cache
   mirror-manager --refresh
   ```

## Project Structure 

```
gitlab-mirror-to-github/
|-- gitlab_mirror/           # Main package
|   |-- __init__.py
|   |-- cli.py              # Command-line interface
|   |-- config.py           # Configuration management
|   |-- manager.py          # Main MirrorManager class
|   |-- client_manager.py   # API client management
|   |-- project_service.py  # GitLab project operations
|   |-- github_service.py   # GitHub repository operations
|   |-- mirror_service.py   # Mirror setup and sync
|   |-- registry.py         # JSON registry management
|   |-- local_operations.py # Local git operations
|-- tests/                  # Test suite
|   |-- __init__.py
|   |-- test_config.py
|-- .env.example           # Environment template
|-- .gitignore
|-- pyproject.toml         # Project configuration
`-- README.md
```

## Configuration 

The tool uses environment variables for configuration:

### Required Environment Variables
- `GITLAB_TOKEN` - GitLab Personal Access Token
- `GITHUB_TOKEN` - GitHub Personal Access Token

### Optional Environment Variables
- `GITLAB_URL` - GitLab instance URL (default: https://gitlab.com)
- `GITHUB_URL` - GitHub instance URL (default: https://github.com)
- `GITLAB_GROUP` - GitLab group to mirror from (default: auto-detect)

### Token Permissions
**GitLab Token Requirements:**
- `api` scope - Full API access

**GitHub Token Requirements:**
- `repo` scope - Full repository access

## Development / Running Locally 

1. **Set up development environment:**
   ```bash
   # Clone and install
   git clone https://gitlab.com/user4302_Projects/coding/python/gitlab-mirror-to-github.git
   cd gitlab-mirror-to-github
   pip install -e ".[dev]"
   ```

2. **Run tests:**
   ```bash
   pytest
   ```

3. **Code formatting:**
   ```bash
   black gitlab_mirror/
   ```

4. **Linting:**
   ```bash
   flake8 gitlab_mirror/
   ```

5. **Type checking:**
   ```bash
   mypy gitlab_mirror/
   ```

## Testing 

Run the test suite:
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=gitlab_mirror

# Run specific test file
pytest tests/test_config.py
```

## Building for Production 

1. **Build the package:**
   ```bash
   python -m build
   ```

2. **Install from wheel:**
   ```bash
   pip install dist/gitlab_mirror_to_github-1.0.0-py3-none-any.whl
   ```

## Deployment 

The tool is distributed as a Python package. Deploy by:

1. **Installing from PyPI** (when published):
   ```bash
   pip install gitlab-mirror-to-github
   ```

2. **Using the entry point:**
   ```bash
   mirror-manager
   ```

## Contributing 

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

For questions, bugs, features, or security, open an issue on GitLab: https://gitlab.com/user4302_Projects/coding/python/gitlab-mirror-to-github/-/issues

## License 

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

![License](https://img.shields.io/badge/license-MIT-blue.svg)

## Support & Contact 

For questions, bugs, features, or security, open an issue on GitLab: https://gitlab.com/user4302_Projects/coding/python/gitlab-mirror-to-github/-/issues

No email or direct support.
