# Contributing to Lab2Hub

Thank you for your interest in contributing! This document provides guidelines for contributing to this project.

## Getting Started

1. **Fork the repository** on GitLab
2. **Clone your fork:**
   ```bash
   git clone https://gitlab.com/your-username/gitlab-mirror-to-github.git
   cd gitlab-mirror-to-github
   # Note: Package will be renamed to lab2hub in future releases
   ```
3. **Set up development environment:**
   ```bash
   pip install -e ".[dev]"
   ```
4. **Create a feature branch:**
   ```bash
   git checkout -b feature/your-feature-name
   ```

## Development Guidelines

### Code Style

- **Python**: Follow PEP 8 style guidelines
- **Formatting**: Use `black` for code formatting
- **Linting**: Use `flake8` for linting
- **Type Checking**: Use `mypy` for type annotations

```bash
# Format code
black lab2hub/

# Lint code
flake8 lab2hub/

# Type check
mypy lab2hub/
```

### Testing

- **Write tests** for new features and bug fixes
- **Run tests** before submitting:
  ```bash
  pytest
  ```
- **Coverage**: Maintain good test coverage
  ```bash
  pytest --cov=lab2hub
  ```

### Commit Messages

Use conventional commit format:
- `feat:` for new features
- `fix:` for bug fixes
- `docs:` for documentation changes
- `test:` for test-related changes
- `refactor:` for code refactoring

Examples:
```
feat: add batch sync functionality
fix: handle GitHub API rate limiting
docs: update installation instructions
```

## Submitting Changes

1. **Ensure all tests pass**
2. **Format code with black**
3. **Commit your changes** with clear messages
4. **Push to your fork**
5. **Create a merge request** on GitLab

## Reporting Issues

For bugs, questions, or feature requests:
- **Open an issue** on GitLab: https://gitlab.com/user4302_Projects/coding/python/gitlab-mirror-to-github/-/issues
- **Provide detailed information**:
  - Steps to reproduce
  - Expected vs actual behavior
  - Environment details (Python version, OS, etc.)

## Security

For security-related issues:
- **Do not open public issues**
- **Report privately** via GitLab issue with "Security" label
- **Wait for confirmation** before disclosing publicly

## Code Review Process

- **All contributions** require review
- **Maintainers** will review and provide feedback
- **Be responsive** to review comments
- **Make requested changes** promptly

## Project Structure

Key areas for contribution:
- `lab2hub/cli.py` - Command-line interface
- `lab2hub/manager.py` - Core business logic
- `lab2hub/services/` - API integration services
- `tests/` - Test suite

## Questions?

- **Open an issue** on GitLab for questions
- **Check existing issues** for similar questions
- **Read the documentation** in README.md

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
