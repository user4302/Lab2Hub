"""Command-line interface for GitLab to GitHub Mirror Manager."""

import sys
from .config import Config
from .manager import MirrorManager


def main():
    """Main entry point for the GitLab to GitHub Mirror Manager CLI.
    
    This function serves as the primary interface for the command-line tool.
    It parses command-line arguments, validates configuration, and delegates
    to the appropriate MirrorManager mode based on user flags.
    
    Supported Operation Modes:
    - Default: Interactive mirror setup mode for creating new mirrors
    - --read-only/-r: Preview mode - view projects without making changes
    - --refresh/-f: Force refresh GitLab project cache, bypassing local cache
    - --sync/-s: Sync mode - trigger immediate sync for existing mirrors
    
    Environment Variables Required:
    - GITLAB_TOKEN: GitLab Personal Access Token with api scope
    - GITHUB_TOKEN: GitHub Personal Access Token with repo scope
    
    Exit Codes:
    - 0: Success
    - 1: Fatal error (configuration, API, or unexpected exception)
    """
    print("GitLab to GitHub Mirror Manager")
    print("=" * 40)
    
    # Parse command-line flags using simple string matching
    # This approach avoids external dependencies and keeps the CLI lightweight
    read_only = "--read-only" in sys.argv or "-r" in sys.argv
    refresh_cache = "--refresh" in sys.argv or "-f" in sys.argv
    sync_mode = "--sync" in sys.argv or "-s" in sys.argv
    
    # Display active operation modes for user awareness
    if read_only:
        print(" READ-ONLY MODE: Will fetch data but not make changes")
    if refresh_cache:
        print(" CACHE REFRESH: Will force refresh GitLab data")
    if sync_mode:
        print(" SYNC MODE: Will trigger sync for existing mirrors")
    print("=" * 40)
    
    # Initialize configuration from environment variables
    config = Config()
    
    # Validate required tokens before proceeding
    # This prevents API calls with invalid credentials
    if not config.validate_tokens():
        print(" Warning: Using default token values.")
        config.show_env_help()  # Show user how to set up tokens properly
        print()
        # Get explicit confirmation before proceeding with invalid tokens
        confirm = input("Do you want to continue with default values? (y/N): ")
        if confirm.lower() != 'y':
            print("Please set the environment variables and try again.")
            return
    
    try:
        # Initialize MirrorManager with configuration and mode settings
        manager = MirrorManager(config, read_only=read_only)
        
        # Route to appropriate mode based on command-line flags
        if sync_mode:
            # Sync mode: Trigger immediate sync for existing mirrors
            manager.run_sync_mode(force_refresh=refresh_cache)
        else:
            # Default mode: Interactive mirror setup and management
            manager.run_cli(force_refresh=refresh_cache)
            
    except Exception as e:
        # Catch-all error handler for unexpected failures
        print(f" Fatal error: {e}")
        sys.exit(1)  # Exit with error code for shell/script integration


if __name__ == "__main__":
    # Execute main function when script is run directly
    # This allows the module to be imported without side effects
    main()
