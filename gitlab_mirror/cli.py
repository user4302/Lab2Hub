"""Command-line interface for GitLab to GitHub Mirror Manager."""

import sys
from .config import Config
from .manager import MirrorManager


def main():
    """Main entry point for the application."""
    print("GitLab to GitHub Mirror Manager")
    print("=" * 40)
    
    # Check for flags
    read_only = "--read-only" in sys.argv or "-r" in sys.argv
    refresh_cache = "--refresh" in sys.argv or "-f" in sys.argv
    
    if read_only:
        print(" READ-ONLY MODE: Will fetch data but not make changes")
    if refresh_cache:
        print(" CACHE REFRESH: Will force refresh GitLab data")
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
        manager.run_cli(force_refresh=refresh_cache)
    except Exception as e:
        print(f" Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
