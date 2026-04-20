# GitLab to GitHub Mirror Manager

A complete, interactive Python CLI tool for managing GitLab to GitHub repository mirroring with 2-way synchronization support.

## Features

- 🔍 **Project Discovery** - Automatically discovers all projects in your GitLab group
- 📝 **Batch Selection** - Select multiple projects using comma-separated input (e.g., "1,2,3" or "1-3")
- 🔄 **One-Click Mirroring** - Creates GitHub repos and sets up GitLab push mirrors
- 🔄 **2-Way Sync** - Configures both push mirror and local git remote for bidirectional workflow
- 🔁 **Manual Sync Trigger** - Force immediate sync of existing mirrors to push existing content
- 💾 **State Persistence** - JSON registry remembers which projects are already mirrored
- 🎯 **Interactive Interface** - User-friendly console menu with status indicators
- 🛡️ **Safe Re-running** - Won't duplicate existing mirrors or configurations

## Prerequisites

**Virtual Environment Required**

This project should always be run inside a virtual environment to ensure dependency isolation and avoid conflicts with system packages.

### Setup with uv (Recommended)

```bash
# Install dependencies and create virtual environment
uv sync

# Activate the virtual environment (if needed manually)
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### Alternative: Traditional venv Setup

```bash
# Create virtual environment
python -m venv venv

# Activate it
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in development mode
pip install -e .
```

## Configuration

### Required Environment Variables

Set these environment variables before running the tool:

```bash
# Required
export GITLAB_TOKEN="your_gitlab_personal_token"
export GITHUB_TOKEN="your_github_personal_token"

# Optional (with defaults)
export GITHUB_USER="user4302"  # Your GitHub username
export GITLAB_GROUP_ID="12345678"  # Your GitLab Group ID
```

### Getting Your Tokens

**GitLab Token:**
1. Go to GitLab → User Settings → Access Tokens
2. Create a personal access token with `api` scope
3. Copy the token

**GitHub Token:**
1. Go to GitHub → Settings → Developer settings → Personal access tokens
2. Generate new token with `repo` scope
3. Copy the token

**GitLab Group ID:**
1. Go to your GitLab group page
2. The Group ID is in the URL: `https://gitlab.com/groups/your-group/-/group_members`
3. Or use the GitLab API to find it

## Usage

### Basic Usage

```bash
# With uv (recommended)
uv run mirror-manager

# Or with activated venv
mirror-manager

# Or directly with python
python -m gitlab_mirror.cli
```

### Sync Mode - Force Mirror Updates

If your mirrors are not syncing existing content automatically, you can trigger manual sync:

```bash
# With uv (recommended)
uv run mirror-manager --sync
# or short form:
uv run mirror-manager -s

# Or with activated venv
mirror-manager --sync
```

This mode:
- Shows only projects that are already mirrored
- Allows you to select which mirrors to sync
- Forces immediate sync of existing content to GitHub
- Useful when GitLab doesn't auto-refresh or when you need to push existing commits

### Interactive Workflow

1. **Run the tool** - It will list all projects in your GitLab group with numbered options
2. **Select projects** - Choose multiple projects using comma-separated input:
   - Individual numbers: `1,3,5`
   - Ranges: `1-4`
   - Mixed: `1,3,5-7`
   - Press Enter to exit
3. **Confirm batch processing** - The tool asks for confirmation before processing multiple projects
4. **Automatic setup** - For each selected project, the tool will:
   - Create the GitHub repository (if needed)
   - Enable GitLab push mirror
   - Add local `github` remote (if in a git directory)
   - Update the registry

### 2-Way Workflow

If you run the script inside your local project directory, it will automatically add the `github` remote, enabling:

```bash
# Pull from GitHub
git pull github main

# Push to both GitLab and GitHub
git push origin main  # Pushes to GitLab (auto-mirrored to GitHub)
git push github main  # Direct push to GitHub
```

## Project Structure

```
gitlab-mirror-to-github/
├── gitlab_mirror/        # Main package
│   ├── __init__.py
│   ├── cli.py            # CLI entry point
│   ├── config.py         # Configuration management
│   └── manager.py        # Core mirroring logic
├── tests/                # Test suite
│   ├── __init__.py
│   └── test_config.py
├── pyproject.toml        # Project configuration and dependencies
├── uv.lock              # Dependency lock file (uv)
├── README.md            # This file
├── .gitignore           # Git ignore file
├── agents.md            # Project AI constitution
├── .env.example         # Environment variables template
└── .cache/mirror_registry.json  # Runtime state (auto-generated)
```

## Registry File

The tool maintains `.cache/mirror_registry.json` to track:

- Which projects are already mirrored
- GitLab project IDs
- GitHub repository URLs
- Setup timestamps

This allows safe re-running without duplicating work.

## Error Handling

The tool includes comprehensive error handling for:

- Invalid or expired tokens
- Network connectivity issues
- API rate limits
- Missing permissions
- Corrupted registry files

## Security Best Practices

- **Never hardcode tokens** - Always use environment variables
- **Token scope minimization** - Only grant necessary permissions
- **Registry file** - Contains no sensitive information, only project metadata
- **Local git config** - Uses HTTPS URLs with embedded tokens for mirrors

## Troubleshooting

### Common Issues

**"Error initializing API clients"**
- Check your tokens are correct and not expired
- Verify network connectivity
- Ensure tokens have required permissions

**"No projects found"**
- Verify your GitLab Group ID is correct
- Check if the group exists and you have access
- Ensure your GitLab token has `api` scope

**"Error creating GitHub repo"**
- Check GitHub token has `repo` scope
- Verify repo name doesn't conflict with existing repos
- Check GitHub API rate limits

**"Mirror already exists"**
- This is normal - the tool detects existing mirrors
- You can choose to re-configure if needed

**"Mirror not syncing existing content"**
- GitLab mirrors only sync NEW commits after setup
- Use sync mode: `uv run mirror-manager --sync`
- Or push any commit to trigger automatic sync
- The sync mode forces immediate push of existing content

### Debug Mode

For detailed error information, run with verbose mode:

```bash
# With uv (recommended)
uv run mirror-manager -v

# Or with Python verbose mode
uv run python -v -m gitlab_mirror.cli
```

## Development

### Code Style

Follows Python PEP 8 guidelines with:
- Clear function and variable names
- Comprehensive docstrings
- Proper error handling
- Type hints where applicable

### Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is open source. Feel free to modify and distribute according to your needs.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Verify your configuration
3. Review the error messages carefully
4. Create an issue with detailed information about your setup and the problem
