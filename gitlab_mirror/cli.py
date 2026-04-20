"""Command-line interface for GitLab to GitHub Mirror Manager."""

import sys
from .config import Config
from .manager import MirrorManager


def main():
    """Main entry point for the application.
    
    Supports multiple operation modes:
    - Default: Interactive mirror setup mode
    - --read-only/-r: View projects without making changes
    - --refresh/-f: Force refresh GitLab project cache
    - --sync/-s: Trigger sync for existing mirrors
    """
    print("GitLab to GitHub Mirror Manager")
    print("=" * 40)
    
    # Parse command line flags
    read_only = "--read-only" in sys.argv or "-r" in sys.argv
    refresh_cache = "--refresh" in sys.argv or "-f" in sys.argv
    sync_mode = "--sync" in sys.argv or "-s" in sys.argv
    
    if read_only:
        print(" READ-ONLY MODE: Will fetch data but not make changes")
    if refresh_cache:
        print(" CACHE REFRESH: Will force refresh GitLab data")
    if sync_mode:
        print(" SYNC MODE: Will trigger sync for existing mirrors")
    print("=" * 40)
    
    # Initialize configuration
    config = Config()
    
    # Check for required environment variables
    if not config.validate_tokens():
        print(" Warning: Using default token values.")
        config.show_env_help()
        print()
        confirm = input("Do you want to continue with default values? (y/N): ")
        if confirm.lower() != 'y':
            print("Please set the environment variables and try again.")
            return
    
    try:
        manager = MirrorManager(config, read_only=read_only)
        if sync_mode:
            manager.run_sync_mode(force_refresh=refresh_cache)
        else:
            manager.run_cli(force_refresh=refresh_cache)
    except Exception as e:
        print(f" Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
